const {test}=require('node:test'),assert=require('node:assert/strict');
const {attempt,completeTable,cached,identity,openTable}=require('../scripts/spoc_batch.cjs');
const fs=require('fs'),os=require('os'),path=require('path'),crypto=require('crypto');
const {outputDirectory,validateBytes,saveDownload}=require('../scripts/spoc_batch.cjs');
const {main,toolbarDownload}=require('../scripts/spoc_batch.cjs');
function selectionFixture({disabled=false,other=0}={}){
 let checked=false,clicks=0;
 const box={count:async()=>1,isEnabled:async()=>!disabled,isChecked:async()=>checked};
 const tr={getByRole:()=>box,locator:()=>({click:async()=>{checked=!checked;}})};
 const page={
  locator:()=>({count:async()=>Number(checked)+other}),
  getByRole:()=>({waitFor:async()=>{},isEnabled:async()=>true,click:async()=>{clicks++;}}),
  waitForEvent:async()=>{throw Error('transfer interrupted');}
 };
 return {tr,page,state:()=>({checked,clicks})};
}
test('toolbar only acts on one enabled, unambiguous selection',async()=>{
 const a=selectionFixture({disabled:true}),f={};
 await toolbarDownload(a.page,a.tr,f,null,{});
 assert.equal(f.download_status,'selection_unavailable');assert.equal(a.state().clicks,0);
 const b=selectionFixture({other:1});
 await assert.rejects(toolbarDownload(b.page,b.tr,{},null,{}),/Existing selection/);
 assert.equal(b.state().clicks,0);
});
test('toolbar unchecks the selected row after a failed download',async()=>{
 const a=selectionFixture();
 await assert.rejects(toolbarDownload(a.page,a.tr,{},null,{}),/interrupted/);
 assert.deepEqual(a.state(),{checked:false,clicks:1});
});
test('one failed download preserves entry and permits next file',async()=>{const a={},b={};assert.equal(await attempt(a,async()=>{throw new Error('timeout')}),false);assert.equal(a.download_status,'retry_pending');assert.equal(await attempt(b,async()=>{b.download_status='downloaded'}),true);assert.equal(b.download_status,'downloaded');});
test('duplicate resource rows count toward platform total',()=>{assert.equal(completeTable([{id:'a'},{id:'a'}],2),true);assert.equal(completeTable([{id:'a'}],2),false);});
test('same filename with changed upload or identity is not same material',()=>{const a={id:'1',filename:'x.pdf',size:'1MB',uploaded_at:'date1'};assert.notEqual(identity(a),identity({...a,uploaded_at:'date2'}));assert.notEqual(identity(a),identity({...a,id:'2'}));});
test('missing cache never suppresses download',()=>{assert.equal(cached({id:'a'},[{id:'a',downloaded_path:'/nonexistent',sha256:'x'}]),undefined);});
test('table navigation retries transient error with bounded attempts',async()=>{let calls=0;const page={waitForResponse:()=>Promise.resolve('response'),goto:async()=>{if(++calls===1)throw Error('network')}};assert.equal(await openTable(page,'url'),'response');assert.equal(calls,2);});
test('persistent navigation failure is retained',async()=>{let calls=0;const page={waitForResponse:()=>Promise.resolve(),goto:async()=>{calls++;throw Error('network')}};await assert.rejects(openTable(page,'url'));assert.equal(calls,2);});
test('cache validates current bytes, not just metadata',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'spoc-cache-'));try{
 const p=path.join(dir,'sample.pdf');fs.writeFileSync(p,'%PDF-1.7 sample');
 const f={id:'a',filename:'sample.pdf',size:'1KB',uploaded_at:'date'};
 const prior={...f,downloaded_path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')};
 assert.equal(cached(f,[prior]),prior);fs.writeFileSync(p,'changed');assert.equal(cached(f,[prior]),undefined);
 }finally{fs.rmSync(dir,{recursive:true});}
});
test('output path resolves aliases and rejects root and siblings',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'spoc-output-'));try{
 assert.equal(outputDirectory(dir,path.join(dir,'run')),path.join(fs.realpathSync(dir),'run'));
 assert.throws(()=>outputDirectory(dir,dir));assert.throws(()=>outputDirectory(dir,dir+'-sibling'));
 }finally{fs.rmSync(dir,{recursive:true});}
});
test('download bytes must match the declared document container',()=>{
 validateBytes(Buffer.from('%PDF-1.7 content'),'a.pdf');validateBytes(Buffer.from('PK\x03\x04data'),'a.pptx');
 assert.throws(()=>validateBytes(Buffer.from('<html>login</html>'),'a.pdf'));
 assert.throws(()=>validateBytes(Buffer.from('{"code":403}'),'a.pdf'));
 assert.throws(()=>validateBytes(Buffer.from('garbage'),'a.pptx'));
 assert.throws(()=>validateBytes(Buffer.alloc(0),'a.txt'));
});
test('timed out save cancels transfer and retains failure',async()=>{
 let cancelled=false;const item={saveAs:()=>new Promise(()=>{}),cancel:async()=>{cancelled=true;}};
 await assert.rejects(saveDownload(item,'unused.pdf',5),/timeout/);assert.equal(cancelled,true);
});
test('completed save validates bytes and closes timeout lifecycle',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'spoc-save-'));try{
 const dest=path.join(dir,'a.pdf');let cancelled=false;
 await saveDownload({saveAs:async p=>fs.writeFileSync(p,'%PDF-1.7 data'),cancel:async()=>{cancelled=true;}},dest,1000);
 assert.equal(cancelled,false);assert.equal(fs.readFileSync(dest,'utf8'),'%PDF-1.7 data');
 }finally{fs.rmSync(dir,{recursive:true});}
});
function fakeBrowser({stuck=false,total=3}={}){
 let current=1,downloads=0;
 const pages=[[
  {id:'a',wjmc:'a.pdf',wjsize:'1KB',czsj:'today'},
  {id:'b',wjmc:'b.pdf',wjsize:'1KB',czsj:'today'}
 ],[{id:'c',wjmc:'c.pdf',wjsize:'1KB',czsj:'today'}]];
 const page={
  goto:async()=>{current=1;},
  waitForResponse:async()=>({status:()=>200,json:async()=>({code:200,content:{total,list:pages[current-1]}})}),
  waitForEvent:async()=>{if(++downloads===1)throw Error('transfer timeout');return {saveAs:async p=>fs.writeFileSync(p,'%PDF-1.7 fixture'),cancel:async()=>{}};},
  getByText:()=>({waitFor:async()=>{},nth:()=>({locator:()=>({count:async()=>1,locator:()=>({count:async()=>1,click:async()=>{}})})})}),
  locator:selector=>{
   if(selector==='body')return {innerText:async()=> 'Example course 文件名',filter:()=>({waitFor:async()=>{}})};
   if(selector==='.ivu-page-item-active')return {count:async()=>1,innerText:async()=>String(stuck?1:current)};
   return {count:async()=>1,isDisabled:async()=>false,getAttribute:async()=>'',click:async()=>{current++;}};
  }
 };
 return {chromium:{launchPersistentContext:async()=>({pages:()=>[page],close:async()=>{}})}};
}
async function batchFixture(options){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'spoc-batch-'));
 try{
  const targets=path.join(root,'targets.json');fs.writeFileSync(targets,JSON.stringify([{course:'Example course',url:'https://spoc.buaa.edu.cn/example'}]));
  return await main(path.join(root,'run'),{work_root:root,targets_manifest:targets,profile_dir:'fixture'},fakeBrowser(options));
 }finally{fs.rmSync(root,{recursive:true});}
}
test('batch completes later rows and pages after one download failure',async()=>{
 const [course]=await batchFixture();assert.equal(course.status,'authenticated_files');assert.equal(course.all_pages_checked,true);
 assert.equal(course.files.length,3);assert.equal(course.pages.length,2);assert.equal(course.pending_downloads.length,1);
 assert.equal(course.files[0].download_status,'retry_pending');assert.equal(course.files[2].download_status,'downloaded');
});
test('unchanged active page blocks completion even with matching row count',async()=>{
 const [course]=await batchFixture({stuck:true});assert.equal(course.status,'verification_blocked');assert.equal(course.all_pages_checked,false);
});
test('over-counted table cannot become a complete cache baseline',async()=>{
 const [course]=await batchFixture({total:1});assert.equal(course.status,'verification_blocked');assert.equal(course.all_pages_checked,false);
});
