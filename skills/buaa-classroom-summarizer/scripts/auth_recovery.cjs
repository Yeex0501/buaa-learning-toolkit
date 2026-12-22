'use strict';

// The caller provides browser/session details and owns cancellation of a login wait.
async function recover(adapter, continuation, report) {
  let session, visible = false, errors = 0;
  try {
    session = await adapter.open(false);
    for (;;) {
      if (session.closed()) { report('window_closed'); return 'window_closed'; }
      let result;
      try { result = await session.check(); errors = 0; }
      catch {
        if (++errors >= 3) { report('verification_error'); return 'verification_error'; }
        await adapter.sleep(); continue;
      }
      if (result === 'authenticated') {
        await session.persist(); await session.close(); session = null;
        report('authenticated'); report('resuming');
        try { await continuation(); }
        catch { report('material_check_error'); return 'material_check_error'; }
        report('checks_completed'); return 'checks_completed';
      }
      if (result === 'permission_denied') { report(result); return result; }
      if (result !== 'login_required') { report('verification_error'); return 'verification_error'; }
      if (!visible) {
        await session.close(); session = null;
        session = await adapter.open(true); visible = true;
        report('waiting_login');
      }
      await adapter.sleep();
    }
  } catch { report('execution_error'); return 'execution_error'; }
  finally { if (session) await session.close().catch(() => {}); }
}
module.exports = { recover };
