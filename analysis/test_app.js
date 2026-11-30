const fs = require('fs');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync('dist/index.html', 'utf8');

const errors = [];
const dom = new JSDOM(html, {
  runScripts: 'dangerously',
  pretendToBeVisual: true,
  url: 'https://example.test/',
  beforeParse(w) {
    w.localStorage.clear?.();
    w.addEventListener('error', e => errors.push('window.error: ' + (e.error?.stack || e.message)));
    const oe = w.console.error.bind(w.console);
    w.console.error = (...a) => { errors.push('console.error: ' + a.join(' ')); oe(...a); };
    // no window.claude -> exercises the "no db / no sample" fallback path
  }
});

setTimeout(() => {
  const d = dom.window.document;
  const fail = m => { console.log('FAIL ' + m); process.exitCode = 1; };
  const ok = m => console.log('ok   ' + m);

  if (errors.length) { errors.forEach(e => console.log('ERR  ' + e)); process.exitCode = 1; }
  else ok('no runtime errors on load');

  const views = ['home','funnel','camp','exp','tasks','base'];
  for (const v of views) {
    errors.length = 0;
    const btn = d.querySelector(`.navb[data-view="${v}"]`);
    if (!btn) { fail('nav button missing: ' + v); continue; }
    btn.dispatchEvent(new dom.window.MouseEvent('click', { bubbles: true }));
    const n = d.getElementById('view').children.length;
    const svgs = d.getElementById('view').querySelectorAll('svg').length;
    const tbls = d.getElementById('view').querySelectorAll('table').length;
    if (errors.length) { errors.forEach(e => console.log('ERR  [' + v + '] ' + e)); fail(v); }
    else if (!n) fail(v + ' rendered nothing');
    else ok(`view ${v.padEnd(7)} sections=${n} svg=${svgs} tables=${tbls}`);
  }

  // --- numeric checks on the Command Center -------------------------
  d.querySelector('.navb[data-view="home"]').dispatchEvent(new dom.window.MouseEvent('click',{bubbles:true}));
  const tiles = [...d.querySelectorAll('.tile')].map(t => ({
    lab: t.querySelector('.lab').textContent, val: t.querySelector('.val').textContent }));
  console.log('\nCOMMAND CENTER TILES');
  tiles.forEach(t => console.log('   ' + t.lab.padEnd(24) + t.val));

  const W = dom.window;
  const c = W.compute();
  console.log('\nCOMPUTED TOTALS');
  const T = c.tot;
  for (const k of ['budget','spend','ident','expected','projIdent','projReg','projConf',
                   'projAttributed','walkins','projTotal','cpa','pace','burn','budgetDelta'])
    console.log('   ' + k.padEnd(16) + (typeof T[k]==='number' ? Math.round(T[k]*100)/100 : T[k]));

  console.log('\nPER CAMPAIGN');
  console.log('   ' + 'id'.padEnd(5) + 'pace'.padStart(7) + 'burn'.padStart(7) + 'cpl'.padStart(7)
    + 'projAtt'.padStart(9) + 'cpa'.padStart(7) + '  plan');
  c.rows.forEach(r => console.log('   ' + r.id.padEnd(5)
    + (r.pace*100).toFixed(0).padStart(6) + '%' + (r.burn*100).toFixed(0).padStart(6) + '%'
    + Math.round(r.cpl).toString().padStart(7) + Math.round(r.projAtt).toString().padStart(9)
    + Math.round(r.cpa).toString().padStart(7) + '  ' + r.plan_attended));

  // --- tool surface --------------------------------------------------
  console.log('\nCOPILOT TOOLS');
  const TOOLS = W.GC && W.GC.TOOLS;
  if (!TOOLS || !TOOLS.length) fail('TOOLS not exposed');
  else {
    TOOLS.forEach(t => {
      try {
        let out;
        if (t.name === 'get_campaign_weekly') out = t.execute({campaign_id:'C02'});
        else if (t.name === 'simulate_reallocation') out = t.execute({from_campaign_id:'C02',to_campaign_id:'C04',amount_inr:20000});
        else if (t.name === 'create_task') out = t.execute({title:'test',owner:'Meera'});
        else if (t.name === 'update_task_status') out = {skipped:true};
        else out = t.execute({});
        const s = JSON.stringify(out);
        console.log('   ok ' + t.name.padEnd(22) + s.length + ' bytes');
      } catch (e) { fail('tool ' + t.name + ': ' + e.message); }
    });
  }

  // reallocation must be non-destructive and directionally right
  const before = W.compute().tot.projTotal;
  const sim = TOOLS.find(t=>t.name==='simulate_reallocation').execute(
    {from_campaign_id:'C02',to_campaign_id:'C04',amount_inr:20000});
  const after = W.compute().tot.projTotal;
  console.log('\nREALLOCATION SIM  ₹20k C02 -> C04');
  console.log('   ' + JSON.stringify(sim.total_projected_attendees));
  console.log('   blended CPA ' + JSON.stringify(sim.blended_cpa_inr));
  if (Math.abs(before - after) > 0.5) fail('simulate_reallocation mutated state');
  else ok('simulation left state untouched');
  if (sim.total_projected_attendees.change <= 0) fail('moving money to the cheaper channel should raise attendance');
  else ok('reallocation direction correct (+' + sim.total_projected_attendees.change + ')');

  // editing a budget must move the projection
  const camps = d.querySelector('.navb[data-view="camp"]');
  camps.dispatchEvent(new dom.window.MouseEvent('click',{bubbles:true}));
  const inp = d.querySelector('input[data-f="planned_budget"][data-id="C04"]');
  if (!inp) fail('budget input missing');
  else {
    const p0 = W.compute().tot.projTotal;
    inp.value = String(+inp.value + 50000);
    inp.dispatchEvent(new dom.window.Event('change', {bubbles:true}));
    setTimeout(() => {
      const p1 = W.compute().tot.projTotal;
      console.log('\nBUDGET EDIT  C04 +₹50k : projected ' + Math.round(p0) + ' -> ' + Math.round(p1));
      if (p1 <= p0) fail('budget edit did not raise the projection');
      else ok('edit propagates to analytics');
      console.log('\n' + (process.exitCode ? 'SOME CHECKS FAILED' : 'ALL CHECKS PASSED'));
    }, 60);
  }
}, 900);
