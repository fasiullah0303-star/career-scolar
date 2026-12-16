/* Browser tests for the Smart Scholarship Matcher and Scholar AI. Run by tests/test_e2e_browser.py against tests/e2e/server.py.
   node tests/e2e/run.js http://127.0.0.1:PORT       exit code 0 only when every check passed. */
const { chromium } = require('playwright');
const B = process.argv[2] || 'http://127.0.0.1:5077';
const results = [], consoleErrors = [];
const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail: ok ? undefined : detail }); };
const PROFILES = {
  pk: { nationality: 'PK', completed: 'bachelors', current_status: 'graduated', desired_degree: 'masters', grading_scale: 'cgpa4', grade: 3.4, countries: ['DE'], subjects: ['computer science'], funding: ['fully_funded'] },
  de: { nationality: 'DE', completed: 'bachelors', current_status: 'graduated', desired_degree: 'masters' },
  nomarks: { nationality: 'PK', completed: 'bachelors', current_status: 'graduated', desired_degree: 'masters', grade: null },
  inter: { nationality: 'PK', completed: 'school', current_status: 'studying', current_level: 'intermediate', desired_degree: 'undergrad', results_awaited: true },
  matric: { nationality: 'PK', completed: 'none', current_status: 'studying', current_level: 'matric', desired_degree: 'school' },
};
const LABELS = ['Eligible', 'Likely Match', 'Needs Verification', 'Insufficient Information', 'Not Eligible'];

async function newPage(br, profile, size = { width: 1280, height: 900 }) {
  const ctx = await br.newContext({ viewport: size });
  await ctx.addInitScript((p) => { window.__csp = []; document.addEventListener('securitypolicyviolation', (e) => window.__csp.push(e.violatedDirective + ' ' + e.blockedURI)); if (p && !localStorage.getItem('cs_profile')) localStorage.setItem('cs_profile', JSON.stringify(p)); }, profile || null);
  const pg = await ctx.newPage();
  pg.on('pageerror', (e) => consoleErrors.push('pageerror: ' + e));
  pg.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) consoleErrors.push(m.text()); });
  pg.on('dialog', (d) => (d.type() === 'prompt' ? d.accept('Renamed chat') : d.accept()));
  return { ctx, pg };
}
const T = async (name, fn) => { try { await fn(); } catch (e) { check(name + ' (threw)', false, String(e).split('\n')[0]); } };
const cards = (pg) => pg.locator('.mx-result');
const hrefs = (pg) => pg.$$eval('.mx-result h3 a', (a) => a.map((x) => x.getAttribute('href')));

(async () => {
  const br = await chromium.launch();

  /* ---- 1/2/4: the seven-step wizard, complete academic details, student from Pakistan */
  await T('wizard', async () => {
    const { ctx, pg } = await newPage(br, null);
    await pg.goto(B + '/scholarship-matcher/profile');
    await pg.click('[data-next]');
    check('step 1 requires nationality', /nationality/i.test(await pg.innerText('#e-nationality')));
    await pg.focus('#f-nationality'); await pg.keyboard.type('Pakistan'); await pg.keyboard.press('Enter');          // keyboard only
    check('keyboard Enter moves to step 2', (await pg.innerText('[data-step-count]')).includes('Step 2'));
    await pg.click('[data-next]');
    check('step 2 requires situation, qualification and level', /current situation/i.test(await pg.innerText('#e-current_status')) && /qualification/i.test(await pg.innerText('#e-completed')) && /study/i.test(await pg.innerText('#e-desired_degree')));
    await pg.selectOption('#f-status', 'graduated'); await pg.selectOption('#f-completed', 'bachelors'); await pg.selectOption('#f-desired', 'masters'); await pg.click('[data-next]');
    await pg.selectOption('#f-scale', 'cgpa4'); await pg.fill('#f-grade', '4.9'); await pg.click('[data-next]');
    check('grade outside the scale is refused', /between 0 and 4/.test(await pg.innerText('#e-grade')));
    await pg.fill('#f-grade', '3.4'); await pg.click('[data-next]');
    await pg.check('input[name=countries][value=DE]', { force: true }); await pg.fill('#f-subjects', 'computer science, data'); await pg.click('[data-next]');
    await pg.click('[data-next]'); await pg.check('input[name=funding][value=fully_funded]', { force: true }); await pg.click('[data-next]');
    check('review shows the answers', (await pg.innerText('[data-review]')).includes('Pakistan') || (await pg.innerText('[data-review]')).includes('PK'));
    await pg.click('[data-submit]'); await pg.waitForURL('**/results'); await pg.waitForSelector('.mx-result', { timeout: 20000 });
    check('results appear after the wizard', await cards(pg).count() > 0);
    await ctx.close();
  });

  /* ---- results: labels, no "Strong", paging, filters, empty state, sort, save, compare */
  await T('results', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk);
    await pg.goto(B + '/scholarship-matcher/results'); await pg.waitForSelector('.mx-result', { timeout: 20000 });
    const text = await pg.innerText('body');
    check('no old "Strong Match" wording', !/Strong Match|Strong matches/.test(text));
    const cats = await pg.$$eval('.mx-cat', (e) => e.map((x) => x.textContent)); check('every card uses a defined status label', cats.length > 0 && cats.every((c) => LABELS.includes(c)), cats.slice(0, 5));
    check('first page holds 20 cards', await cards(pg).count() === 20);
    const total = parseInt((await pg.innerText('[data-count]')).match(/^(\d+)/)[1], 10);
    check('count text shows the true total and what is shown', /showing 20/.test(await pg.innerText('[data-count]')) && total > 20);
    check('preference caption is not called eligibility', (await pg.locator('.mx-scorecap').first().innerText()).includes('Preference') || (await pg.locator('.mx-scorecap').first().innerText()).includes('Not scored'));
    let guard = 0;
    while (await pg.locator('[data-more]').count() && guard++ < 20) { const n = await cards(pg).count(); await pg.click('[data-more]'); await pg.waitForFunction((n0) => document.querySelectorAll('.mx-result').length > n0 || !document.querySelector('[data-more]'), n, { timeout: 15000 }); }
    const all = await hrefs(pg);
    check('Load more reaches every result without duplicates', all.length === total && new Set(all).size === total, { shown: all.length, total, unique: new Set(all).size });
    check('end-of-results message', /You have seen all/.test(await pg.innerText('.mx-more')));
    await pg.selectOption('[data-f=country]', 'DE'); await pg.waitForFunction(() => /\d+ result/.test(document.querySelector('[data-count]').textContent));
    await pg.waitForTimeout(600);
    const de = await pg.$$eval('.mx-result .mx-meta span:first-child', (s) => s.map((x) => x.textContent));
    check('country filter applies to the whole set, not one page', de.length > 0 && de.every((c) => c === 'Germany'), de.slice(0, 3));
    await pg.fill('[data-f=subject]', 'zzzz-no-such-subject'); await pg.waitForSelector('.mx-empty', { timeout: 10000 });
    check('empty search shows the empty state', /No Matching Scholarships Found/.test(await pg.innerText('[data-list]')));
    await pg.click('[data-reset]'); await pg.waitForSelector('.mx-result', { timeout: 10000 });
    check('reset brings the results back', await cards(pg).count() > 0);
    await pg.selectOption('[data-sort]', 'deadline'); await pg.waitForTimeout(700);
    check('sort change reloads from page 1', await cards(pg).count() === 20);
    await pg.locator('.mx-result [data-save-id]').first().click();
    check('saving updates the saved counter', (await pg.innerText('[data-saved-count]')).trim() !== '0');
    const boxes = pg.locator('.mx-result input[type=checkbox]'); await boxes.nth(0).check(); await boxes.nth(1).check();
    check('compare bar appears', await pg.isVisible('[data-comparebar]'));
    await pg.click('[data-comparebar] a'); await pg.waitForSelector('.mx-table', { timeout: 15000 });
    check('comparison table has two scholarships and an eligibility row', (await pg.locator('.mx-table thead th').count()) === 3 && (await pg.innerText('.mx-table')).includes('Eligibility'));
    check('no CSP violations on results/compare', (await pg.evaluate(() => window.__csp)).length === 0);
    await ctx.close();
  });

  /* ---- 5/7: a German student, unknown nationality eligibility, detail breakdown */
  await T('germany and unknown nationality', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.de);
    await pg.goto(B + '/scholarship-matcher/results'); await pg.waitForSelector('.mx-result', { timeout: 20000 });
    const cats = await pg.$$eval('.mx-cat', (e) => e.map((x) => x.textContent));
    check('a German profile gets no unproven "Eligible"', !cats.includes('Eligible'), cats);
    check('most results ask for verification', cats.filter((c) => c === 'Needs Verification').length >= cats.length / 2);
    const first = (await hrefs(pg))[0];
    await pg.goto(B + first); await pg.waitForSelector('[data-breakdown] .mx-checks', { timeout: 15000 });
    const body = await pg.innerText('[data-breakdown]');
    check('detail explains the unknown nationality list', /nationalit/i.test(body) && /official/i.test(body));
    check('detail separates eligibility from preference', /Preference match/.test(body) && /not eligibility|not a chance/i.test(body));
    check('detail shows the official link', await pg.locator("a:has-text('Open official application page')").count() > 0);
    await ctx.close();
  });

  /* ---- 3: missing marks;  6: school-level students */
  await T('missing marks', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.nomarks);
    await pg.goto(B + '/scholarship-matcher/results'); await pg.waitForSelector('.mx-result', { timeout: 20000 });
    check('a student with no grade still gets results', await cards(pg).count() > 0);
    check('missing marks are never shown as "Not met"', !(await pg.innerText('[data-list]')).includes('Minimum grade: Not met'));
    await ctx.close();
  });
  await T('school level', async () => {
    const { ctx, pg } = await newPage(br, null);
    await pg.goto(B + '/scholarship-matcher/profile');
    await pg.selectOption('#f-nationality', 'PK'); await pg.click('[data-next]');
    check('studying-only fields are hidden until chosen', !(await pg.isVisible('#f-level')));
    await pg.selectOption('#f-status', 'studying');
    check('"what are you studying now" appears', await pg.isVisible('#f-level'));
    await pg.selectOption('#f-level', 'matric'); await pg.selectOption('#f-completed', 'none'); await pg.selectOption('#f-desired', 'school');
    check('"results awaited" is offered', await pg.isVisible('input[name=results_awaited]'));
    await pg.click('[data-next]');
    check('school students see no CGPA options', await pg.$$eval('#f-scale option[value^=cgpa]', (o) => o.every((x) => x.hidden && x.disabled)));
    check('school note is shown and research fields are hidden', await pg.isVisible('[data-school-note]') && !(await pg.isVisible('[data-university-only]')));
    for (let i = 0; i < 4; i++) await pg.click('[data-next]');
    await pg.click('[data-submit]'); await pg.waitForURL('**/results');
    await pg.waitForSelector('.mx-result, .mx-empty', { timeout: 20000 });
    const empty = await pg.locator('.mx-empty').count(), n = await cards(pg).count();
    check('matric profile: only school-level scholarships, or an honest empty state', empty === 1 || (await pg.$$eval('.mx-result .mx-meta span:nth-child(2)', (s) => s.every((x) => /Matric|Grade 10|Grade 9|Intermediate/.test(x.textContent)))), { empty, n });
    await ctx.close();
    const b = await newPage(br, PROFILES.inter);
    await b.pg.goto(B + '/scholarship-matcher/results'); await b.pg.waitForSelector('.mx-result, .mx-empty', { timeout: 20000 });
    check('an intermediate student still finishing school gets results', await b.pg.locator('.mx-result').count() > 0);
    await b.ctx.close();
  });

  /* ---- dashboard + tracker */
  await T('dashboard', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk);
    await pg.goto(B + '/scholarship-matcher/results'); await pg.waitForSelector('.mx-result', { timeout: 20000 });
    await pg.locator('.mx-result [data-save-id]').first().click();
    await pg.goto(B + '/scholarship-matcher/dashboard'); await pg.waitForSelector('[data-cards] .mx-stat', { timeout: 15000 });
    check('dashboard counts are real numbers', /\d/.test(await pg.innerText('[data-cards]')) && !/NaN|undefined/.test(await pg.innerText('[data-cards]')));
    await pg.waitForSelector('.mx-bar-row', { timeout: 15000 });
    await pg.waitForSelector('[data-saved] select', { timeout: 10000 }); await pg.selectOption('[data-saved] select', 'Preparing');
    await pg.waitForSelector('.mx-col .mx-item', { timeout: 15000 });
    check('tracker moves a saved scholarship to a status column', await pg.locator('.mx-col .mx-item').count() === 1);
    await ctx.close();
  });

  /* ---- 10-15: Scholar AI */
  await T('scholar ai', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk);
    await pg.goto(B + '/scholarship-matcher/assistant');
    check('welcome state', await pg.isVisible('[data-welcome]'));
    await pg.fill('[data-input]', 'What is IELTS?'); await pg.keyboard.press('Enter'); await pg.waitForSelector('.ai-msg.assistant h4', { timeout: 15000 });
    check('markdown renders and HTML is inert', (await pg.locator('.ai-msg strong').count()) > 0 && (await pg.locator('.ai-msg li').count()) >= 2 && (await pg.locator('.ai-msg img').count()) === 0 && !(await pg.evaluate(() => window.__xss)));
    const nAssist = await pg.locator('.ai-msg.assistant').count();
    await pg.fill('[data-input]', 'أريد منحة دراسية في ألمانيا'); await pg.keyboard.press('Enter');
    await pg.waitForFunction((n) => document.querySelectorAll('.ai-msg.assistant').length > n && !document.querySelector('.ai-typing'), nAssist, { timeout: 15000 });
    check('Arabic message is kept intact and the bubbles pick their own direction', (await pg.locator('.ai-msg.user').last().innerText()).includes('منحة') && (await pg.locator('.ai-msg.assistant').last().innerText()).includes('منحة') && (await pg.locator('.ai-msg').last().getAttribute('dir')) === 'auto');
    check('welcome stays hidden after follow-ups', !(await pg.isVisible('[data-welcome]')));
    await pg.locator('[data-new]:visible').first().click();
    check('New Chat starts a fresh conversation', (await pg.isVisible('[data-welcome]')) && (await pg.locator('.ai-msg').count()) === 0);
    await pg.fill('[data-input]', 'Second chat question'); await pg.keyboard.press('Enter'); await pg.waitForSelector('.ai-msg.assistant', { timeout: 15000 });
    check('the second chat has none of the first chat', !(await pg.innerText('[data-msgs]')).includes('IELTS'));
    check('two conversations are listed', await pg.locator('.ai-item').count() === 2);
    await pg.locator('.ai-item').nth(1).locator('.ai-open-chat').click();
    const old = await pg.innerText('[data-msgs]'); check('reopening an old conversation restores it alone', old.includes('IELTS') && !old.includes('Second chat question'));
    await pg.locator('.ai-item').first().locator('.ai-menu button').click(); await pg.click(".ai-menu-list button:has-text('Rename')");
    check('rename works', (await pg.innerText('[data-list]')).includes('Renamed chat'));
    await pg.fill('[data-search]', 'zzzz-nothing'); await pg.waitForTimeout(500); check('conversation search with no match', await pg.locator('.ai-item').count() === 0);
    await pg.fill('[data-search]', ''); await pg.waitForTimeout(400);
    const before = await pg.locator('.ai-item').count();
    await pg.locator('.ai-item').first().locator('.ai-menu button').click(); await pg.click(".ai-menu-list button:has-text('Delete')");
    check('delete (after confirmation) removes only that conversation', (await pg.locator('.ai-item').count()) === before - 1);
    await pg.reload(); check('conversations survive a reload', (await pg.locator('.ai-item').count()) === before - 1);
    /* failures */
    for (const [mode, expect] of [['model', /unavailable/i], ['timeout', /too long/i], ['ratelimit', /busy/i], ['key', /unavailable/i]]) {
      await fetch(B + '/__reset_breaker'); await pg.locator('[data-new]:visible').first().click(); await pg.fill('[data-input]', 'MODE:' + mode); await pg.keyboard.press('Enter');
      await pg.waitForSelector('.ai-msg.error', { timeout: 15000 });
      const t = await pg.locator('.ai-msg.error').last().innerText();
      check('Groq ' + mode + ' shows a calm error with retry', expect.test(t) && !/gsk_|fake-model|Traceback/.test(t) && (await pg.locator('.ai-msg.error button').count()) > 0, t.slice(0, 80));
    }
    await pg.locator('[data-new]:visible').first().click(); await pg.fill('[data-input]', 'SLOW answer'); await pg.keyboard.press('Enter'); await pg.click('[data-stop]');
    await pg.waitForSelector('.ai-msg.error', { timeout: 10000 }); check('Stop ends a slow answer', true);
    await pg.fill('[data-input]', 'offline now'); await ctx.setOffline(true); await pg.keyboard.press('Enter'); await pg.waitForSelector('.ai-msg.error:last-child', { timeout: 10000 }); await ctx.setOffline(false);
    check('offline shows an error, not a blank page', (await pg.locator('.ai-msg.error').last().innerText()).length > 5);
    await pg.goto(B + '/scholarship-matcher/assistant?s=1'); await pg.waitForSelector('[data-context]:not([hidden])', { timeout: 10000 });
    check('scholarship context banner', (await pg.innerText('[data-context] strong')).length > 3);
    check('no CSP violations in Scholar AI', (await pg.evaluate(() => window.__csp)).length === 0);
    await ctx.close();
  });

  /* ---- 18: mobile navigation and the AI drawer */
  await T('mobile', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk, { width: 390, height: 800 });
    await pg.goto(B + '/scholarship-matcher');
    await pg.click('[data-sidebar-open]'); await pg.waitForTimeout(400);
    check('site menu opens on mobile and links to the Matcher', await pg.locator('#sidebar a[href="/scholarship-matcher"]').first().isVisible());
    await pg.click('.sb-close');
    await pg.goto(B + '/scholarship-matcher/assistant'); await pg.click('[data-open-side]'); await pg.waitForTimeout(400);
    check('conversation drawer opens on mobile', await pg.locator('#ai-side [data-new]').isVisible() && await pg.evaluate(() => document.querySelector('.ai-app').classList.contains('side-open')));
    await pg.locator('#ai-side [data-new]').click(); await pg.waitForTimeout(500);
    check('drawer closes after New Chat', !(await pg.evaluate(() => document.querySelector('.ai-app').classList.contains('side-open'))));
    await pg.goto(B + '/scholarship-matcher/profile');
    check('wizard fits a phone screen', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await ctx.close();
  });

  /* ---- overflow on every new page at seven widths */
  await T('overflow', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk); const over = {};
    for (const w of [360, 390, 430, 768, 1024, 1280, 1440]) {
      await pg.setViewportSize({ width: w, height: 800 });
      for (const p of ['/scholarship-matcher', '/scholarship-matcher/profile', '/scholarship-matcher/results', '/scholarship-matcher/dashboard', '/scholarship-matcher/assistant', '/scholarship-matcher/scholarship/1', '/scholarship-matcher/compare', '/']) {
        await pg.goto(B + p); await pg.waitForTimeout(350);
        const sw = await pg.evaluate(() => document.documentElement.scrollWidth); if (sw > w + 1) over[w + p] = sw;
      }
    }
    check('no horizontal overflow at 360-1440px on any matcher page', Object.keys(over).length === 0, over);
    await ctx.close();
  });

  /* ---- Scholar AI responsive layout at the seven requested viewports, a landscape phone and a keyboard-sized screen */
  await T('ai layout', async () => {
    const SIZES = [[360, 800], [390, 844], [430, 932], [768, 1024], [1024, 768], [1366, 768], [1920, 1080], [844, 390], [932, 430]];
    for (const [w, h] of SIZES) {
      const { ctx, pg } = await newPage(br, PROFILES.pk, { width: w, height: h });
      await pg.goto(B + '/scholarship-matcher/assistant'); await pg.waitForTimeout(300);
      const tag = w + 'x' + h; const mobile = w < 768;
      // a message long enough to wrap, a long unbroken word, and Arabic text: nothing may clip or overflow
      await pg.fill('[data-input]', 'What is IELTS? ' + 'averyveryverylongunbrokenwordthatmustwrapinsidethebubble'.repeat(2) + ' أريد منحة دراسية في ألمانيا');
      await pg.keyboard.press('Enter');
      await pg.waitForFunction(() => document.querySelectorAll('.ai-msg.assistant').length > 0 && !document.querySelector('.ai-typing'), null, { timeout: 15000 });
      await pg.waitForTimeout(300);
      const m = await pg.evaluate(() => {
        const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect(); return { x: b.x, y: b.y, r: b.right, b: b.bottom, w: b.width, h: b.height }; };
        const msgs = [...document.querySelectorAll('.ai-msg')].map((e) => { const b = e.getBoundingClientRect(); return { r: b.right, l: b.left, sw: e.scrollWidth, cw: e.clientWidth }; });
        const side = document.querySelector('.ai-side'), sb = side.getBoundingClientRect();
        const btn = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect(); return { w: b.width, h: b.height }; };
        return { docW: document.documentElement.scrollWidth, vw: innerWidth, vh: innerHeight, input: r('[data-input]'), send: r('[data-send]'), app: r('.ai-app'), form: r('.ai-form'), msgs,
          sideVisible: getComputedStyle(side).visibility !== 'hidden' && sb.right > 0 && sb.left < innerWidth, sideW: sb.width, title: getComputedStyle(document.querySelector('.ai-title')).fontSize,
          font: getComputedStyle(document.querySelector('.ai-msg.assistant')).fontSize, send_: btn('[data-send]'), copy: btn('.ai-actions button') };
      });
      check(tag + ': no horizontal scrolling', m.docW <= m.vw + 1, m.docW);
      if (mobile || h <= 520) check(tag + ': the chat uses the full screen width', await pg.evaluate(() => document.querySelector('.ai-main').getBoundingClientRect().width >= innerWidth - 2));
      check(tag + ': messages are not clipped', m.msgs.every((x) => x.l >= -1 && x.r <= m.vw + 1 && x.sw <= x.cw + 2), JSON.stringify(m.msgs.slice(0, 2)));
      check(tag + ': input box and Send are fully on screen', m.input && m.input.x >= 0 && m.input.r <= m.vw + 1 && m.input.b <= m.vh + 1 && m.send.r <= m.vw + 1 && m.send.b <= m.vh + 1, JSON.stringify([m.input, m.send]));
      check(tag + ': input and Send do not overlap', m.input.r <= m.send.x + 1);
      check(tag + ': readable text and tap targets', parseFloat(m.font) >= 15.5 && m.send_.h >= 44 && m.send_.w >= 44 && m.copy.h >= 36, JSON.stringify([m.font, m.send_, m.copy]));
      check(tag + ': title is a normal size, not a page heading', parseFloat(m.title) <= 20, m.title);
      if (mobile || h <= 520) {
        check(tag + ': sidebar hidden by default', !m.sideVisible);
        await pg.click('[data-open-side]'); await pg.waitForTimeout(450);
        const open = await pg.evaluate(() => { const b = document.querySelector('.ai-side').getBoundingClientRect(); return { l: b.left, r: b.right, vw: innerWidth, nb: document.querySelector('#ai-side [data-new]').getBoundingClientRect().bottom, vh: innerHeight }; });
        check(tag + ': drawer opens inside the screen and leaves room for the chat', open.l >= -1 && open.r <= open.vw * 0.92 && open.nb <= open.vh, JSON.stringify(open));
        await pg.keyboard.press('Escape'); await pg.waitForTimeout(450);
        check(tag + ': drawer closes with Escape', !(await pg.evaluate(() => document.querySelector('.ai-app').classList.contains('side-open'))));
      } else {
        check(tag + ': sidebar visible and the chat keeps most of the width', m.sideVisible && m.app.w - m.sideW >= (w >= 1366 ? 780 : w >= 1024 ? 480 : 440), JSON.stringify([m.app.w, m.sideW]));
        if (w >= 1366) check(tag + ': desktop uses the width (messages wider than 700px)', (await pg.evaluate(() => document.querySelector('.ai-msgs').getBoundingClientRect().width)) >= (w >= 1920 ? 900 : 660));
      }
      await ctx.close();
    }
    // keyboard: a phone whose visible height shrinks to ~45% must still show the composer and the newest message
    const { ctx, pg } = await newPage(br, PROFILES.pk, { width: 390, height: 844 });
    await pg.goto(B + '/scholarship-matcher/assistant'); await pg.fill('[data-input]', 'hello'); await pg.keyboard.press('Enter');
    await pg.waitForFunction(() => document.querySelectorAll('.ai-msg.assistant').length > 0 && !document.querySelector('.ai-typing'), null, { timeout: 15000 });
    await pg.setViewportSize({ width: 390, height: 380 }); await pg.waitForTimeout(400);
    const k = await pg.evaluate(() => { const i = document.querySelector('[data-input]').getBoundingClientRect(), f = document.querySelector('.ai-form').getBoundingClientRect(); return { ib: i.bottom, it: i.top, vh: innerHeight, fb: f.bottom, dw: document.documentElement.scrollWidth }; });
    check('keyboard-sized screen: composer stays visible', k.ib <= k.vh + 1 && k.it >= 0 && k.dw <= 391, JSON.stringify(k));
    await pg.fill('[data-input]', 'line one\nline two\nline three\nline four\nline five\nline six\nline seven\nline eight');
    const grown = await pg.evaluate(() => { const i = document.querySelector('[data-input]').getBoundingClientRect(); return { h: i.height, b: i.bottom, vh: innerHeight }; });
    check('a long draft grows but never fills the screen or leaves it', grown.h <= grown.vh * 0.5 && grown.b <= grown.vh + 1, JSON.stringify(grown));
    await ctx.close();
  });


  /* ---- Scholar AI v3: long replies, alignment, italics, too-long input, retry, full screen */
  await T('scholar ai v3', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk, { width: 1366, height: 768 });
    await pg.goto(B + '/scholarship-matcher/assistant');
    const send = async (t) => { const n = await pg.locator('.ai-msg.assistant:not(.error)').count(); await pg.fill('[data-input]', t); await pg.keyboard.press('Enter');
      await pg.waitForFunction((k) => document.querySelectorAll('.ai-msg.assistant').length > k && !document.querySelector('.ai-typing'), n, { timeout: 15000 }); };
    await send('LONGREPLY first');
    const len = await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_ai_chats'))[0].messages.slice(-1)[0].content.length);
    check('the first reply is longer than 2000 characters', len > 2000, len);
    await send('And a short follow-up'); await send('Third question'); await send('LONGREPLY again'); await send('Fourth, after two long replies');
    check('follow-ups after long replies all get answers (no 2000-character error)', (await pg.locator('.ai-msg.error').count()) === 0 && (await pg.locator('.ai-msg.assistant').count()) === 5, await pg.locator('.ai-msg.error').allInnerTexts());

    const a = await pg.evaluate(() => { const u = document.querySelector('.ai-msg.user').getBoundingClientRect(), s = document.querySelector('.ai-msg.assistant').getBoundingClientRect(), m = document.querySelector('.ai-msgs').getBoundingClientRect(); return { ul: u.left, ur: u.right, ua: u.width, sl: s.left, sr: s.right, sw: s.width, ml: m.left, mr: m.right }; });
    check('user messages sit on the right, assistant messages on the left', a.ur >= a.mr - 2 && a.sl <= a.ml + 2 && a.ul > a.sl + 40 && a.sr < a.mr + 1, JSON.stringify(a));
    check('both message types have a sensible maximum width', a.ua <= 740 && a.sw <= 900, JSON.stringify(a));

    await send('ITALIC please');
    const md = await pg.evaluate(() => { const el = [...document.querySelectorAll('.ai-msg.assistant')].pop(); return { em: [...el.querySelectorAll('em')].map((x) => x.textContent), strong: [...el.querySelectorAll('strong')].map((x) => x.textContent), a: [...el.querySelectorAll('a')].map((x) => x.getAttribute('href') + '|' + x.rel), li: el.querySelectorAll('li').length, text: el.textContent, scripts: el.querySelectorAll('script').length, xss: window.__xss || 0 }; });
    check('italic text is rendered as emphasis, without literal asterisks around it', md.em.join() === 'italic words' && !/\*italic words\*/.test(md.text), JSON.stringify(md));
    check('bold, links and lists still work', md.strong.includes('bold words') && md.a[0].startsWith(B + '/guides|noopener') && md.li === 2, JSON.stringify(md));
    check('math like 2*3*4 and spaced asterisks stay literal, and no script runs', md.text.includes('2*3*4') && md.text.includes('* not emphasis *') && md.scripts === 0 && md.xss === 0, JSON.stringify(md));

    // a message over 2000 characters is refused in the page, the text stays in the box, and nothing is added to the chat
    const before = await pg.locator('.ai-msg.user').count();
    await pg.fill('[data-input]', 'x'.repeat(2100)); await pg.keyboard.press('Enter'); await pg.waitForTimeout(200);
    check('over-long message: clear inline error, text kept, nothing sent', /2100 characters/.test(await pg.innerText('[data-error]')) && (await pg.inputValue('[data-input]')).length === 2100 && (await pg.locator('.ai-msg.user').count()) === before);
    await pg.fill('[data-input]', 'y'.repeat(2000)); await pg.waitForTimeout(100);
    check('the error clears once the text fits', await pg.locator('[data-error]').isHidden());
    await pg.fill('[data-input]', '');

    // failure then Retry: the question appears once, never duplicated
    const users0 = await pg.locator('.ai-msg.user').count();
    await fetch(B + '/__reset_breaker'); await pg.fill('[data-input]', 'MODE:ratelimit try'); await pg.keyboard.press('Enter'); await pg.waitForSelector('.ai-msg.error', { timeout: 10000 });
    check('provider overload shows a friendly message and Retry', /busy right now/.test(await pg.innerText('.ai-msg.error')) && (await pg.locator('.ai-msg.error button', { hasText: 'Retry' }).count()) === 1);
    await pg.click('.ai-msg.error button:has-text("Retry")'); await pg.waitForSelector('.ai-msg.error', { timeout: 10000 }); await pg.waitForTimeout(300);
    check('Retry does not duplicate the question', (await pg.locator('.ai-msg.user').count()) === users0 + 1 && (await pg.locator('.ai-msg.error').count()) === 1);


    // busy provider: countdown, one automatic retry, then the answer; and the listings fallback
    {
      const { ctx: c2, pg: p2 } = await newPage(br, PROFILES.pk, { width: 1280, height: 800 });
      let posts = 0; p2.on('request', (r) => { if (r.url().endsWith('/api/ai/chat') && r.method() === 'POST') posts++; });
      await fetch(B + '/__reset_breaker'); await p2.goto(B + '/scholarship-matcher/assistant'); await p2.fill('[data-input]', 'FLAKY question'); await p2.keyboard.press('Enter');
      await p2.waitForSelector('.ai-wait-note:not(:empty)', { timeout: 8000 });
      check('busy provider: the page shows a countdown', /Trying again in \d+ second/.test(await p2.innerText('.ai-wait-note')));
      await p2.waitForFunction(() => [...document.querySelectorAll('.ai-msg.assistant')].some((e) => /Recovered after the wait/.test(e.textContent)), null, { timeout: 15000 });
      check('after the wait it recovers by itself (one automatic provider retry; a 1.5 s send-pause bounce may add one more request) with no error bubble', posts >= 2 && posts <= 3 && (await p2.locator('.ai-msg.error').count()) === 0, posts);
      await fetch(B + '/__reset_breaker'); await p2.fill('[data-input]', 'BUSY fully funded masters scholarships in Germany'); await p2.keyboard.press('Enter');
      await p2.waitForFunction(() => [...document.querySelectorAll('.ai-msg.assistant')].some((e) => /cannot write an explanation right now/.test(e.textContent)), null, { timeout: 10000 });
      const fb = await p2.evaluate(() => { const e = [...document.querySelectorAll('.ai-msg.assistant')].filter((x) => /cannot write an explanation right now/.test(x.textContent)).pop(); const last = [...document.querySelectorAll('.ai-msg')].pop(); return { links: e.querySelectorAll('a').length, err: e.classList.contains('error'), retry: !!last.querySelector('button'), text: e.textContent.slice(0, 160) }; });
      check('busy provider on a listing search: matching listings with links are shown instead of an error', fb.links >= 2 && !fb.err && fb.retry, JSON.stringify(fb));
      // a second question while the provider is cooling down gets the pages at once, with no countdown and no provider request
      await p2.fill('[data-input]', 'what is a scholarship'); await p2.keyboard.press('Enter');
      await p2.waitForFunction(() => [...document.querySelectorAll('.ai-msg.assistant')].some((e) => /Meanwhile you can use Scholar Career directly/.test(e.textContent)), null, { timeout: 10000 });
      check('during a provider cooldown the page shows our own links at once, no countdown', (await p2.locator('.ai-wait-note:not(:empty)').count()) === 0);
      // Stop cancels the countdown
      await fetch(B + '/__reset_breaker'); await p2.fill('[data-input]', 'FLAKY second'); await p2.keyboard.press('Enter'); await p2.waitForSelector('.ai-wait-note:not(:empty)', { timeout: 8000 });
      const before = posts; await p2.click('[data-stop]'); await p2.waitForTimeout(3000);
      check('Stop cancels the automatic retry', posts === before && (await p2.locator('[data-stop]').isHidden()), [posts, before]);
      await c2.close();
    }
    // full screen
    await pg.goto(B + '/scholarship-matcher/assistant'); await pg.waitForSelector('.ai-msg.assistant');
    const msgsBefore = await pg.locator('.ai-msg').count();
    check('a Full screen button is visible', await pg.locator('[data-expand]').isVisible() && /Full screen/.test(await pg.innerText('[data-expand]')));
    const r0 = await pg.evaluate(() => { const sc = document.querySelector('[data-scroll]'); sc.scrollTop = Math.floor((sc.scrollHeight - sc.clientHeight) / 2); return sc.scrollTop / Math.max(1, sc.scrollHeight - sc.clientHeight); });
    await pg.click('[data-expand]'); await pg.waitForTimeout(400);
    const f = await pg.evaluate(() => { const r = document.querySelector('.ai-app').getBoundingClientRect(), i = document.querySelector('[data-input]').getBoundingClientRect(), top = document.elementFromPoint(20, 20);
      return { l: r.left, t: r.top, w: r.width, h: r.height, vw: innerWidth, vh: innerHeight, ib: i.bottom, it: i.top, topInApp: !!(top && top.closest('.ai-app')), cls: document.querySelector('.ai-app').classList.contains('expanded'), ratio: (() => { const sc = document.querySelector('[data-scroll]'); return sc.scrollTop / Math.max(1, sc.scrollHeight - sc.clientHeight); })(), pressed: document.querySelector('[data-expand]').getAttribute('aria-pressed'), label: document.querySelector('[data-expand]').innerText, fsEl: !!document.fullscreenElement, hScroll: document.documentElement.scrollWidth - innerWidth }; });
    check('full screen: the chat covers the whole viewport and hides the site chrome', f.cls && Math.abs(f.w - f.vw) <= 1 && Math.abs(f.h - f.vh) <= 1 && f.l === 0 && f.t === 0 && f.topInApp, JSON.stringify(f));
    check('full screen: the input stays visible, the button says Exit full screen', f.ib <= f.vh + 1 && f.it >= 0 && f.pressed === 'true' && /Exit full screen/.test(f.label) && f.hScroll <= 1, JSON.stringify(f));
    check('full screen: the reading position is kept (same relative place)', Math.abs(f.ratio - r0) < 0.2, JSON.stringify([r0, f.ratio]));
    await send('Typing while in full screen');
    check('full screen: the user can keep chatting', (await pg.locator('.ai-msg').count()) === msgsBefore + 2);
    await pg.keyboard.press('Escape'); await pg.waitForTimeout(400);
    let e = await pg.evaluate(() => ({ cls: document.querySelector('.ai-app').classList.contains('expanded'), fsEl: !!document.fullscreenElement, n: document.querySelectorAll('.ai-msg').length, pressed: document.querySelector('[data-expand]').getAttribute('aria-pressed') }));
    check('Escape leaves full screen and the conversation is intact', !e.cls && !e.fsEl && e.n === msgsBefore + 2 && e.pressed === 'false', JSON.stringify(e));
    await pg.click('[data-expand]'); await pg.waitForTimeout(300); await pg.click('[data-expand]'); await pg.waitForTimeout(300);
    e = await pg.evaluate(() => ({ cls: document.querySelector('.ai-app').classList.contains('expanded'), n: document.querySelectorAll('.ai-msg').length, header: (document.querySelector('header, .topbar') || { getBoundingClientRect: () => ({ height: 1 }) }).getBoundingClientRect().height > 0 }));
    check('the Exit button returns to the normal layout, conversation intact', !e.cls && e.n === msgsBefore + 2 && e.header, JSON.stringify(e));
    // the CSS fallback (no Fullscreen API, as on iPhone Safari)
    await pg.evaluate(() => { Element.prototype.requestFullscreen = undefined; Element.prototype.webkitRequestFullscreen = undefined; });
    await pg.click('[data-expand]'); await pg.waitForTimeout(300);
    check('without the Fullscreen API the expanded layout still works', await pg.evaluate(() => document.querySelector('.ai-app').classList.contains('expanded') && !document.fullscreenElement));
    await pg.keyboard.press('Escape'); await pg.waitForTimeout(200);
    check('and Escape closes it', await pg.evaluate(() => !document.querySelector('.ai-app').classList.contains('expanded')));
    await ctx.close();

    for (const [w, h] of [[320, 568], [360, 740], [390, 844], [430, 932]]) {
      const c = await newPage(br, PROFILES.pk, { width: w, height: h });
      await c.pg.goto(B + '/scholarship-matcher/assistant'); await c.pg.fill('[data-input]', 'ITALIC small screen'); await c.pg.keyboard.press('Enter'); await c.pg.waitForFunction(() => document.querySelectorAll('.ai-msg.assistant').length > 0 && !document.querySelector('.ai-typing'), null, { timeout: 15000 });
      await c.pg.click('[data-expand]'); await c.pg.waitForTimeout(300);
      const m = await c.pg.evaluate(() => { const r = document.querySelector('.ai-app').getBoundingClientRect(), i = document.querySelector('[data-input]').getBoundingClientRect(), s = document.querySelector('[data-send]').getBoundingClientRect(), x = document.querySelector('[data-expand]').getBoundingClientRect();
        return { w: r.width, h: r.height, vw: innerWidth, vh: innerHeight, ib: i.bottom, sr: s.right, sb: s.bottom, sh: s.height, xh: x.height, xw: x.width, dw: document.documentElement.scrollWidth }; });
      check(w + 'px expanded: fills the screen, nothing overflows, input and Send reachable', Math.abs(m.w - m.vw) <= 1 && Math.abs(m.h - m.vh) <= 1 && m.dw <= m.vw + 1 && m.ib <= m.vh + 1 && m.sr <= m.vw + 1 && m.sb <= m.vh + 1, JSON.stringify(m));
      check(w + 'px: touch targets are comfortable (Send and the full-screen button at least 44px)', m.sh >= 44 && m.xh >= 44 && m.xw >= 44, JSON.stringify(m));
      await c.pg.click('[data-expand]'); await c.pg.waitForTimeout(200);
      check(w + 'px: exit returns to the normal layout', await c.pg.evaluate(() => !document.querySelector('.ai-app').classList.contains('expanded')));
      await c.ctx.close();
    }
  });

  check('no console errors or page errors during the run', consoleErrors.length === 0, consoleErrors.slice(0, 5));
  await br.close();
  const failed = results.filter((r) => !r.ok);
  console.log(JSON.stringify({ passed: results.length - failed.length, failed: failed.length, failures: failed }, null, 1));
  process.exit(failed.length ? 1 : 0);
})().catch((e) => { console.error('harness crashed:', e); process.exit(2); });
