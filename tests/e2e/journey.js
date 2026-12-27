/* A student's whole journey in a real browser: search, filter by nationality, build a profile, see results, save, open Scholar Manager,
   check the profile is shared, upload a document, set a reminder, then export and import everything.
   Run by tests/test_e2e_journey.py against tests/e2e/server.py.   node tests/e2e/journey.js http://127.0.0.1:PORT */
const { chromium } = require('playwright');
const fs = require('fs'), os = require('os'), path = require('path');
const B = process.argv[2] || 'http://127.0.0.1:5077';
const results = [], errors = [];
const check = (name, ok, detail) => results.push({ name, ok: !!ok, detail: ok ? undefined : detail });
const PDF = '%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n';

(async () => {
  const br = await chromium.launch();
  const ctx = await br.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
  const pg = await ctx.newPage();
  pg.on('pageerror', (e) => errors.push('pageerror: ' + e));
  pg.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push(m.text()); });
  const step = async (name, fn) => { try { await fn(); } catch (e) { check(name + ' (threw)', false, String(e).split('\n')[0]); } };

  await step('search', async () => {
    await pg.goto(B + '/scholarships?q=master', { waitUntil: 'networkidle' });
    check('search shows results', (await pg.locator('a[href^="/scholarships/"]').count()) > 0);
  });
  await step('nationality filter', async () => {
    await pg.goto(B + '/scholarships?nat=PK', { waitUntil: 'networkidle' });
    check('nationality filter is applied and named', /My nationality/i.test(await pg.innerText('main')) && (await pg.locator('a[href^="/scholarships/"]').count()) > 0);
  });
  await step('profile', async () => {
    await pg.goto(B + '/scholarship-matcher/discover/profile', { waitUntil: 'networkidle' });
    await pg.selectOption('#p-nat', 'PK'); await pg.selectOption('#p-degree', 'masters'); await pg.selectOption('#p-completed', 'bachelors');
    await pg.selectOption('#p-status', 'graduated').catch(() => {});
    await pg.click('button[type=submit]');
    await pg.waitForTimeout(800);
    const prof = await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_profile') || 'null'));
    check('the profile is saved in the browser', prof && prof.nationality === 'PK' && prof.desired_degree === 'masters', JSON.stringify(prof));
  });
  await step('results', async () => {
    await pg.goto(B + '/scholarship-matcher/discover', { waitUntil: 'networkidle' });
    check('results are shown for the profile', (await pg.locator('[data-save-id], a[href^="/scholarships/"]').count()) > 0);
  });
  await step('save', async () => {
    await pg.goto(B + '/scholarships', { waitUntil: 'networkidle' });
    await pg.locator('[data-save-id]').first().click();
    const saved = await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_saved') || '[]'));
    check('a listing is saved', saved.length === 1, JSON.stringify(saved));
  });
  await step('manager and shared profile', async () => {
    await pg.goto(B + '/scholar-manager', { waitUntil: 'networkidle' });
    check('Scholar Manager opens without a login, on the Overview', /Add from Scholar Career/.test(await pg.innerText('main')));
    await pg.goto(B + '/cv-builder', { waitUntil: 'networkidle' });
    const nat = await pg.evaluate(() => { const e = document.querySelector('[name="nationality"], #cv-nationality'); return e ? e.value : null; });
    const prof = await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_profile') || '{}'));
    check('one shared profile: the CV builder reads the same saved profile', prof.nationality === 'PK' && (nat === null || /PK|Pakistan/i.test(nat)), String(nat));
  });
  let oid = null;
  await step('add, upload, remind', async () => {
    await pg.goto(B + '/scholar-manager/opportunities', { waitUntil: 'networkidle' });
    const made = await pg.evaluate(async (pdf) => {
      const o = await SM.api('POST', 'opportunities', { title: 'Journey Scholarship', organization: 'Org', category: 'scholarship', country_code: 'DE', deadline_date: '2099-01-31' });
      const fd = new FormData(); fd.append('title', 'My CV'); fd.append('category', 'cv'); fd.append('file', new Blob([pdf], { type: 'application/pdf' }), 'cv.pdf');
      const d = await SM.api('POST', 'documents', fd);
      let bad = null; try { const f2 = new FormData(); f2.append('title', ''); f2.append('category', 'cv'); await SM.api('POST', 'documents', f2); } catch (e) { bad = e.fields || e.message; }
      const r = await SM.api('POST', 'reminders', { opportunity_id: o.id, kind: 'deadline', remind_at: '2098-12-25T09:00:00Z', title: 'Check the portal' }).catch((e) => ({ error: e.message }));
      return { oid: o.id, did: d.id, bad, r };
    }, PDF);
    oid = made.oid;
    check('a document uploads', !!made.did, JSON.stringify(made));
    check('a bad upload names the wrong fields', made.bad && typeof made.bad === 'object' && 'title' in made.bad && 'file' in made.bad, JSON.stringify(made.bad));
    check('a reminder is set', made.r && !made.r.error, JSON.stringify(made.r));
    await pg.goto(B + '/scholar-manager/documents', { waitUntil: 'networkidle' });
    check('the document is listed in the vault', /My CV/.test(await pg.innerText('main')));
  });
  await step('export and import', async () => {
    await pg.goto(B + '/scholar-manager/settings', { waitUntil: 'networkidle' });
    const [dl] = await Promise.all([pg.waitForEvent('download'), pg.click('[data-backup]')]);
    const file = path.join(os.tmpdir(), 'journey-backup-' + Date.now() + '.json'); await dl.saveAs(file);
    const j = JSON.parse(fs.readFileSync(file, 'utf8'));
    check('the full backup holds records, a document file and saved listings', j.format === 'scholar-manager-backup' && j.files.length === 1 && j.local && j.local.cs_saved, Object.keys(j).join());
    await pg.evaluate(async () => { localStorage.clear(); await new Promise((r) => { const q = indexedDB.deleteDatabase('scholar-manager-local'); q.onsuccess = q.onerror = q.onblocked = r; }); });
    await pg.goto(B + '/scholar-manager/settings', { waitUntil: 'networkidle' });
    await pg.setInputFiles('[data-restore-file]', file);
    await pg.locator('button', { hasText: 'Restore backup' }).click();
    await pg.waitForURL('**/scholar-manager', { timeout: 10000 });
    await pg.goto(B + '/scholar-manager/opportunities', { waitUntil: 'networkidle' });
    check('import brings the opportunity back', /Journey Scholarship/.test(await pg.innerText('main')));
    await pg.goto(B + '/scholar-manager/documents', { waitUntil: 'networkidle' });
    check('import brings the document back', /My CV/.test(await pg.innerText('main')));
    const saved = await pg.evaluate(() => localStorage.getItem('cs_saved'));
    check('import brings the saved list back', saved && JSON.parse(saved).length === 1, saved);
    fs.unlinkSync(file);
  });
  check('no script errors during the whole journey', errors.length === 0, errors.slice(0, 3).join(' | '));
  await br.close();
  const failed = results.filter((r) => !r.ok);
  console.log(JSON.stringify({ passed: results.length - failed.length, failed: failed.length, failures: failed }, null, 1));
  process.exit(failed.length ? 1 : 0);
})();
