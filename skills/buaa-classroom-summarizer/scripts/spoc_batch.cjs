'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2),'utf8'),hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const identity=f=>JSON.stringify([f.id,f.filename,f.size,f.uploaded_at]);
function cached(f,prior){return prior.find(p=>{try{return identity(f)===identity(p)&&p.downloaded_path&&p.sha256&&hash(p.downloaded_path)===p.sha256;}catch{return false;}});}
async function attempt(f,fn){try{await fn();return true;}catch(e){f.download_status='retry_pending';f.download_error=e.name+': '+e.message.split('\n')[0];return false;}}
function completeTable(files,total){return files.length===total;}
function outputDirectory(workRoot,requested){
 const root=fs.realpathSync(workRoot),absolute=path.resolve(requested);
 const out=fs.existsSync(absolute)?fs.realpathSync(absolute):path.join(fs.realpathSync(path.dirname(absolute)),path.basename(absolute));
 const relative=path.relative(root,out);
 if(!relative||relative==='..'||relative.startsWith('..'+path.sep)||path.isAbsolute(relative))throw Error('output outside work root');
 fs.mkdirSync(out,{recursive:true});return out;
}
function validateBytes(bytes,filename){
 if(!bytes.length)throw Error('empty download');
 const prefix=bytes.subarray(0,512).toString('utf8').trimStart();
 if(/^(<!doctype|<html|\{\s*"(?:code|error|message)")/i.test(prefix))throw Error('download returned an error document');
 const ext=path.extname(filename).toLowerCase();
 if(ext==='.mp4'&&bytes.subarray(4,8).toString()!=='ftyp')throw Error('MP4 signature mismatch');
 if(ext==='.pdf'&&!bytes.subarray(0,1024).includes(Buffer.from('%PDF-')))throw Error('PDF signature mismatch');
 if(['.pptx','.docx','.zip'].includes(ext)&&bytes.subarray(0,2).toString()!=='PK')throw Error('ZIP container signature mismatch');
 if(['.ppt','.doc'].includes(ext)&&bytes.subarray(0,8).toString('hex')!=='d0cf11e0a1b11ae1')throw Error('Office container signature mismatch');
}
async function saveDownload(item,dest,timeout=300000){
 let timer;
 try{
  await Promise.race([item.saveAs(dest),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('download transfer timeout')),timeout);})]);
  validateBytes(fs.readFileSync(dest),dest);
 }catch(e){await item.cancel().catch(()=>{});throw e;}finally{clearTimeout(timer);}
}
async function toolbarDownload(page,tr,f,folder,config){
 const box=tr.getByRole('checkbox'), selected=page.locator('tbody input:checked');
 if(await box.count()!==1 || !await box.isEnabled()){
  f.download_status='selection_unavailable';return;
 }
 if(await selected.count() || await box.isChecked())throw Error('Existing selection');
 const toggle=tr.locator('label.ivu-checkbox-wrapper');
 const timeout=config.download_timeout_ms || 300000;
 try{
  await toggle.click({timeout:5000});
  if(!await box.isChecked() || await selected.count()!==1)throw Error('Ambiguous toolbar selection');
  const button=page.getByRole('button',{name:/下载/});
  await button.waitFor({state:'visible',timeout:5000});
  if(!await button.isEnabled()){f.download_status='selection_unavailable';return;}
  const [item]=await Promise.all([
   page.waitForEvent('download',{predicate:d=>d.suggestedFilename()==='课程文件.zip',timeout}),
   button.click({timeout:5000})
  ]);
  const tmp=fs.mkdtempSync(path.join(folder,'selection-'));
  const archive=path.join(tmp,'bundle.zip'),dest=path.join(tmp,'file',f.filename);
  fs.mkdirSync(path.dirname(dest));
  await saveDownload(item,archive,timeout);
  const result=require('node:child_process').spawnSync(config.python || 'python',
   ['-X','utf8',path.join(__dirname,'spoc_single_file.py'),archive,dest],
   {encoding:'utf8',timeout,windowsHide:true});
  if(result.error)throw result.error;
  if(result.status!==0)throw Error(result.stderr.trim() || 'Invalid toolbar archive');
  validateBytes(fs.readFileSync(dest),dest);
  fs.unlinkSync(archive);
  f.downloaded_path=dest;f.sha256=hash(dest);f.download_status='downloaded';f.downloadable=true;
 }finally{
  if(await box.isChecked())await toggle.click({timeout:5000});
 }
}
async function openTable(page,url){
 let last;
 for(let n=0;n<2;n++){
  const event=page.waitForResponse(r=>r.url().includes('/kcwj/queryListPageXs'),{timeout:30000});event.catch(()=>{});
  try{await page.goto(url,{waitUntil:'domcontentloaded',timeout:45000});return await event;}catch(e){last=e;await event.catch(()=>{});}
 }
 throw last;
}
async function main(out,config,browserAPI){
 const root=fs.realpathSync(config.work_root);
 out=outputDirectory(root,out);
 const manifests=[];
 for(const d of fs.readdirSync(root,{withFileTypes:true}).filter(d=>d.isDirectory())){const p=path.join(root,d.name,'spoc-all-pages.json');if(path.dirname(p)!==out&&fs.existsSync(p)){try{const rows=read(p);if(Array.isArray(rows))manifests.push({rows,time:fs.statSync(p).mtimeMs});}catch{}}}
 manifests.sort((a,b)=>b.time-a.time);
 const targets=read(config.targets_manifest);
 const {chromium}=browserAPI || require(config.playwright_module || 'playwright');
 const route=config.proxy_mode==='system'?{}:{proxy:{server:'direct://'},args:['--no-proxy-server']};
 const ctx=await chromium.launchPersistentContext(config.profile_dir,{channel:config.browser_channel || 'chrome',headless:true,acceptDownloads:true,...route});const results=[];
 try{const page=ctx.pages()[0];await page.goto('https://spoc.buaa.edu.cn/',{waitUntil:'domcontentloaded',timeout:45000});
 for(const target of targets){
  const previous=manifests.flatMap(m=>m.rows.filter(c=>c.course===target.course&&c.url===target.url&&c.all_pages_checked).flatMap(c=>c.files||[]));
  const result={course:target.course,url:target.url,checked_at:new Date().toISOString(),files:[],pages:[]},dir=path.join(out,'spoc-all-pages',target.course);fs.mkdirSync(dir,{recursive:true});
  try{let event;let response=await openTable(page,target.url);
   for(let n=1;n<=100;n++){
    await page.getByText('文件名',{exact:true}).waitFor({state:'visible',timeout:15000});
    await page.locator('body').filter({hasText:target.course}).waitFor({state:'visible',timeout:15000});
    const payload=await response.json(),body=await page.locator('body').innerText();
    if(response.status()!==200||String(payload.code)!=='200'||!body.includes(target.course))throw Error('Course table verification failed');
    const active=page.locator('.ivu-page-item-active');
    if(await active.count()){if(Number((await active.innerText()).trim())!==n)throw Error('Pagination did not advance');}
    else if(n>1)throw Error('Current page cannot be verified');
    if(!payload.content||!Array.isArray(payload.content.list)||!Number.isInteger(Number(payload.content.total))||Number(payload.content.total)<0)throw Error('Malformed file table');
    const total=Number(payload.content.total);if(n>1&&total!==result.total_rows)throw Error('File table changed during pagination');
    save(path.join(dir,`page-${n}-api.json`),payload);fs.writeFileSync(path.join(dir,`page-${n}.txt`),body);result.total_rows=total;result.pages.push({page:n,table_verified:true});
    const occurrences=new Map();
    for(const row of payload.content.list||[]){
     const f={id:row.id,filename:row.wjmc,size:row.wjsize,uploaded_at:row.czsj,page:n};result.files.push(f);
     const occurrence=occurrences.get(f.filename)||0;occurrences.set(f.filename,occurrence+1);
     const link=page.getByText(f.filename,{exact:true}).nth(occurrence),tr=link.locator('xpath=ancestor::tr'),button=tr.locator('.ivu-icon-md-download');
     f.downloadable=(await tr.count())===1&&(await button.count())===1;
     const old=cached(f,[...result.files.slice(0,-1),...previous]);f.cache_status=old?'verified_cached_bytes':previous.some(p=>identity(f)===identity(p))?'known_identity':'new_or_changed';
     if(old){f.downloaded_path=old.downloaded_path;f.sha256=old.sha256;f.download_status='cached';continue;}
     f.download_method=f.downloadable?'row':'toolbar';
     const video=config.include_videos===true && /\.mp4$/i.test(f.filename);
     if((!video&&!/\.(pdf|pptx?|docx?|zip|r|txt|csv|tsv)$/i.test(f.filename))||(config.exclude_download_names || []).includes(f.filename)){f.download_status='listed_only';continue;}
     const repeated=result.files.slice(0,-1).find(p=>identity(p)===identity(f)&&p.download_status==='retry_pending');
     if(repeated){f.download_status='retry_pending';f.download_error=repeated.download_error;continue;}
     await attempt(f,async()=>{
      if(!f.filename || /[\\/:]/.test(f.filename) || path.basename(f.filename)!==f.filename)throw Error('Invalid material filename');
      if(await tr.count()!==1)throw Error('File row not found');
      const slot=crypto.createHash('sha256').update(identity(f)).digest('hex').slice(0,20),folder=path.join(dir,slot);fs.mkdirSync(folder,{recursive:true});
      if(!f.downloadable)return toolbarDownload(page,tr,f,folder,config);
      const waiting=page.waitForEvent('download',{predicate:item=>item.suggestedFilename()===f.filename,timeout:config.download_timeout_ms || 300000});waiting.catch(()=>{});
      await button.click({timeout:10000});const item=await waiting;
      const dest=path.join(folder,path.basename(f.filename));await saveDownload(item,dest,config.download_timeout_ms || 300000);
      f.downloaded_path=dest;f.sha256=hash(dest);f.download_status='downloaded';
     });
    }
    save(path.join(out,'spoc-all-pages.json'),[...results,result]);if(result.files.length>=result.total_rows){break;}
    const next=page.locator('.ivu-page-next,button.btn-next');if(!await next.count()||await next.isDisabled()||(await next.getAttribute('class')||'').includes('disabled'))throw Error('pagination incomplete');
    event=page.waitForResponse(r=>r.url().includes('/kcwj/queryListPageXs'),{timeout:30000});event.catch(()=>{});await next.click();response=await event;
   }
   if(!completeTable(result.files,result.total_rows))throw Error('file table count mismatch');
   result.all_pages_checked=true;
   result.unique_file_count=new Set(result.files.map(identity)).size;
   result.status='authenticated_files';result.pending_downloads=result.files.filter(f=>f.download_status==='retry_pending').map(f=>({id:f.id,filename:f.filename,error:f.download_error}));
  }catch(e){result.all_pages_checked=false;result.status='verification_blocked';result.error=e.name+': '+e.message.split('\n')[0];}
  results.push(result);save(path.join(out,'spoc-all-pages.json'),results);console.log(JSON.stringify({course:result.course,status:result.status,total:result.total_rows,checked:result.files.length,pending_downloads:result.pending_downloads?.length,error:result.error}));
 }
 }finally{await ctx.close();}return results;
}
if(require.main===module)main(process.argv[2],read(process.argv[3])).catch(e=>{console.error(e.name+': '+e.message.split('\n')[0]);process.exitCode=1;});
module.exports={identity,cached,attempt,completeTable,openTable,outputDirectory,validateBytes,saveDownload,toolbarDownload,main};
