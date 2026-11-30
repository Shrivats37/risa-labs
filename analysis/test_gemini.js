/* Mocks the Gemini endpoint to prove the tool-calling loop:
   turn 1 -> model asks for two tools; turn 2 -> model answers with text. */
const fs = require('fs');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync('dist/index.html', 'utf8');

let calls = [];
const dom = new JSDOM(html, {
  runScripts: 'dangerously', pretendToBeVisual: true, url: 'https://deployed.test/',
  beforeParse(w) {
    w.localStorage.setItem('cfdn27.v1.aikey', 'TEST-KEY');
    w.fetch = async (url, opts = {}) => {
      // the /api/chat probe must say "no proxy" so the page falls back to the key
      if (String(url).includes('/api/chat') && (opts.method || 'GET') === 'GET')
        return { ok: true, json: async () => ({ ready: false }) };
      const body = JSON.parse(opts.body);
      calls.push(body);
      const n = body.contents.length;
      if (n === 1) {
        return { ok: true, status: 200, json: async () => ({ candidates: [{ content: { parts: [
          { functionCall: { name: 'get_summary', args: {} } },
          { functionCall: { name: 'get_campaigns', args: {} } }
        ]}}]})};
      }
      return { ok: true, status: 200, json: async () => ({ candidates: [{ content: { parts: [
        { text: 'Pace is **95%** of plan.\n\n- C01 is behind\n- C02 is overspending' }
      ]}}]})};
    };
  }
});

setTimeout(async () => {
  const W = dom.window, d = W.document;
  const fail = m => { console.log('FAIL ' + m); process.exitCode = 1; };
  const ok = m => console.log('ok   ' + m);

  if (W.AI.mode !== 'gemini') return fail('expected gemini mode, got ' + W.AI.mode);
  ok('backend detected: ' + W.AI.mode + ' (' + W.AI.label() + ')');

  d.getElementById('q').value = 'Where are we behind?';
  await W.send();
  await new Promise(r => setTimeout(r, 400));

  if (calls.length !== 2) return fail('expected 2 upstream calls, got ' + calls.length);
  ok('tool loop ran ' + calls.length + ' turns');

  const t1 = calls[0];
  if (!t1.system_instruction?.parts?.[0]?.text?.includes('Growth Copilot'))
    fail('system instruction not sent');
  else ok('system instruction sent separately (' + t1.system_instruction.parts[0].text.length + ' chars)');

  const decls = t1.tools[0].function_declarations;
  ok('declared ' + decls.length + ' tools: ' + decls.map(x => x.name).join(', '));
  const withParams = decls.filter(x => x.parameters);
  ok(withParams.length + ' tools carry a parameter schema');
  if (t1.contents[0].parts[0].text.includes('You are the Growth Copilot'))
    fail('system prompt leaked into the user turn');
  else ok('user turn carries only the question');

  const fr = calls[1].contents[2].parts;
  if (!fr[0].functionResponse) return fail('tool results not returned to the model');
  ok('fed back ' + fr.length + ' functionResponse parts: ' + fr.map(p => p.functionResponse.name).join(', '));
  const payload = fr[0].functionResponse.response.result;
  if (!payload.projected_attendees_total) fail('get_summary payload looks empty');
  else ok('get_summary returned live figures (projected total ' + payload.projected_attendees_total + ')');

  const msgs = d.querySelectorAll('#copbody .msg.a');
  const last = msgs[msgs.length - 1];
  if (!last.querySelector('.body b')) fail('markdown bold not rendered');
  else ok('answer rendered: "' + last.querySelector('.body').textContent.slice(0, 44) + '…"');
  const tags = [...last.querySelectorAll('.tooltag')].map(t => t.textContent);
  ok('tool chips shown in UI: ' + tags.join(', '));

  console.log('\n' + (process.exitCode ? 'SOME CHECKS FAILED' : 'ALL CHECKS PASSED'));
}, 900);
