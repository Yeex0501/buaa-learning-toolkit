const {test}=require('node:test'),assert=require('node:assert/strict');
const {recover}=require('../scripts/auth_recovery.cjs');
function fixture(sequence){
 const events=[],states=[];
 return {events,states,adapter:{sleep:async()=>{},open:async visible=>{
  events.push(['open',visible]);return {closed:()=>false,check:async()=>{const x=sequence.shift();if(x instanceof Error)throw x;return x;},persist:async()=>events.push(['persist']),close:async()=>events.push(['close'])};
 }},report:x=>states.push(x),next:async()=>events.push(['continue'])};
}
test('authenticated profile closes before continuation',async()=>{
 const f=fixture(['authenticated']);assert.equal(await recover(f.adapter,f.next,f.report),'checks_completed');
 assert.deepEqual(f.events,[['open',false],['persist'],['close'],['continue']]);
});
test('login waits across polls and continues without chat acknowledgement',async()=>{
 const f=fixture(['login_required','login_required','authenticated']);await recover(f.adapter,f.next,f.report);
 assert.deepEqual(f.states,['waiting_login','authenticated','resuming','checks_completed']);
 assert.deepEqual(f.events,[['open',false],['close'],['open',true],['persist'],['close'],['continue']]);
});
test('permission denial preserves boundary',async()=>{
 const f=fixture(['permission_denied']);await recover(f.adapter,f.next,f.report);
 assert(!f.events.some(x=>x[0]==='continue'));assert.deepEqual(f.states,['permission_denied']);
});
test('persistent check errors are verification errors',async()=>{
 const f=fixture([new Error(),new Error(),new Error()]);await recover(f.adapter,f.next,f.report);
 assert.deepEqual(f.states,['verification_error']);
});
test('closed window ends recovery',async()=>{
 const f=fixture([]);f.adapter.open=async()=>({closed:()=>true,close:async()=>{}});
 assert.equal(await recover(f.adapter,f.next,f.report),'window_closed');
});
test('material failure remains separate from authentication',async()=>{
 const f=fixture(['authenticated']);await recover(f.adapter,async()=>{throw Error();},f.report);
 assert.equal(f.states.at(-1),'material_check_error');
});
test('one site proceeds while another waits',async()=>{
 const a=fixture(['authenticated']),b=fixture(['login_required','authenticated']);let release;
 b.adapter.sleep=()=>new Promise(r=>{release=r;});const pending=recover(b.adapter,b.next,b.report);
 await recover(a.adapter,a.next,a.report);assert(a.states.includes('checks_completed'));assert(!b.states.includes('checks_completed'));
 release();await pending;assert(b.states.includes('checks_completed'));
});
test('unknown check state is not a login prompt',async()=>{
 const f=fixture(['unknown']);assert.equal(await recover(f.adapter,f.next,f.report),'verification_error');
 assert(!f.states.includes('waiting_login'));
});
