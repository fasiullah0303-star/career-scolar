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
const T = async (name, fn) => { if (process.env.ONLY && !name.includes(process.env.ONLY)) return; try { await fn(); } catch (e) { check(name + ' (threw)', false, String(e).split('\n')[0]); } };

(async () => {
  const br = await chromium.launch();

  /* ---- Discover is the only matcher: profile form, results, detail with eligibility check, saved page with tracker, old URLs redirect */
  await T('discover', async () => {
    const { ctx, pg } = await newPage(br, null);
    const r = await pg.goto(B + '/scholarship-matcher/profile');
    check('old profile URL lands on the Discover profile (one hop)', pg.url().endsWith('/scholarship-matcher/discover/profile') && r.request().redirectedFrom() !== null);
    check('old pages are not served any more', !(await pg.locator('[data-mx-page], .mx-result').count()));
    await pg.selectOption('#p-nat', 'PK'); await pg.selectOption('#p-degree', 'masters'); await pg.selectOption('#p-completed', 'bachelors');
    await pg.selectOption('#p-status', 'studying');
    check('"studying" asks what you are studying now', await pg.locator('#p-level').isVisible());
    await pg.click('button[type=submit]');
    check('a missing level is refused', /studying now/i.test(await pg.innerText('[data-dc-error]')));
    await pg.selectOption('#p-level', 'undergrad'); await pg.selectOption('#p-scale', 'cgpa4'); await pg.fill('#p-grade', '3.4');
    await pg.click('button[type=submit]'); await pg.waitForURL('**/scholarship-matcher/discover', { timeout: 10000 });
    const stored = await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_profile')));
    check('profile saved on this device with the old fields', stored.nationality === 'PK' && stored.current_level === 'undergrad' && 'results_awaited' in stored && 'age_range' in stored);
    await pg.waitForSelector('.dc-card', { timeout: 15000 });
    check('saving the profile opens the Discover matches', true);
    check('results show real match percentages', (await pg.locator('.dc-card [data-dc-pct], .dc-card .dc-ring-wrap').count()) > 0);
    const first = await pg.locator('.dc-card h3 a').first().getAttribute('href');
    await pg.goto(B + first); await pg.waitForSelector('[data-dc-elig]:not([hidden])', { timeout: 15000 });
    const cat = await pg.innerText('[data-dc-elig-cat]');
    check('detail shows the eligibility check with its own label', LABELS.includes(cat), cat);
    check('every check is listed', (await pg.locator('[data-dc-elig-checks] li').count()) >= 4);
    await pg.click('[data-dc-save]');
    await pg.goto(B + '/scholarship-matcher/discover/saved'); await pg.waitForSelector('.dc-card');
    await pg.selectOption('.dc-track-select', 'Preparing');
    check('application tracker keeps the status', (await pg.evaluate(() => Object.values(JSON.parse(localStorage.getItem('cs_apps') || '{}')))).includes('Preparing') && /Preparing/.test(await pg.innerText('[data-dc-board]')));
    await pg.goto(B + '/scholarship-matcher/dashboard');
    check('old dashboard URL lands on Discover', pg.url().endsWith('/scholarship-matcher/discover'));
    await ctx.close();
  });


  /* ---- 10-15: Scholar AI */
  /* ---- Scholar Buddy 3.0: the event-based Director reacts to meaningful moments only ---- */
  await T('scholar buddy director', async () => {
    const { ctx, pg } = await newPage(br, null);
    const state = () => pg.getAttribute('[data-sb]', 'data-state');
    const fire = (d) => pg.evaluate((x) => document.dispatchEvent(new CustomEvent('cs-buddy', { detail: x })), d);
    const idle = () => pg.waitForFunction(() => document.querySelector('[data-sb]').getAttribute('data-state') === 'idle', null, { timeout: 20000 });
    const bub = () => pg.evaluate(() => { const b = document.querySelector('[data-sb-bubble]'); return b.hidden ? '' : b.textContent; });
    await pg.goto(B + '/scholarship-matcher/discover'); await pg.waitForSelector('.sb-char');
    await pg.waitForSelector('[data-sb-bubble]:not([hidden])', { timeout: 6000 });
    check('welcome speaks once, with the approved line', (await bub()) === 'Welcome to Scholar Career!');
    await idle(); await pg.waitForTimeout(6500); await idle();
    await fire({ ev: 'save', n: 1 }); await pg.waitForTimeout(300);
    check('saving a scholarship gets a thumbs-up and no bubble', (await state()) === 'thumbs' && (await bub()) === '');
    await idle();
    await fire({ ev: 'appstatus', st: 'Accepted' }); await pg.waitForTimeout(300);
    check('an accepted application gets applause and Congratulations', (await state()) === 'clap' && (await bub()) === 'Congratulations!');
    await idle();
    await pg.waitForTimeout(10200);
    await fire({ ev: 'appstatus', st: 'Rejected' }); await pg.waitForTimeout(300);
    check('a rejection gets a calm nod and an encouraging line', (await state()) === 'nod' && (await bub()) === 'Keep going. Every application counts.');
    await idle();
    await fire({ ev: 'appstatus', st: 'Preparing' }); await pg.waitForTimeout(300);
    check('tracker statuses share one 10 s cooldown', (await pg.evaluate(() => JSON.parse(sessionStorage.getItem('cs_buddy_s')).n.appPrep)) === undefined);
    await pg.waitForTimeout(10000);
    await fire({ ev: 'matches', n: 4 }); await pg.waitForTimeout(300);
    check('first matches celebrate with the approved line', (await state()) === 'excited' && /found matches/.test(await bub()));
    await idle();
    await fire({ ev: 'matches', n: 4 }); await pg.waitForTimeout(300);
    check('the same match count again is ignored', (await state()) !== 'excited' && (await pg.evaluate(() => JSON.parse(sessionStorage.getItem('cs_buddy_s')).n.matchesFirst)) === 1);
    /* the reading guard: nothing visible happens while the page is being scrolled, it waits for a calm moment */
    await pg.waitForTimeout(8000);
    await pg.evaluate(() => { window.dispatchEvent(new Event('scroll')); });
    await fire({ ev: 'remind' }); await pg.waitForTimeout(500);
    check('while scrolling, a reaction waits instead of interrupting', (await state()) !== 'thumbs');
    await pg.waitForFunction(() => document.querySelector('[data-sb]').getAttribute('data-state') === 'thumbs', null, { timeout: 6000 });
    check('and it plays once the page is calm again', true);
    await idle();
    /* scrolling, mouse moves and ordinary clicks never trigger anything */
    await pg.mouse.move(600, 300); await pg.mouse.wheel(0, 400); await pg.mouse.click(700, 400); await pg.waitForTimeout(600);
    check('scrolling, mouse moves and plain clicks cause no reaction', !['thumbs', 'nod', 'cheer', 'excited', 'clap', 'surprised', 'wave'].includes(await state()));
    /* Quiet Mode silences everything autonomous but still answers the visitor's own actions */
    await pg.evaluate(() => { const v = JSON.parse(localStorage.getItem('cs_buddy') || '{}'); v.quiet = true; localStorage.setItem('cs_buddy', JSON.stringify(v)); });
    await pg.reload(); await pg.waitForSelector('.sb-char'); await pg.waitForTimeout(500);
    await fire({ ev: 'page', page: 'compare' });
    check('Quiet Mode: no unprompted reactions', (await pg.evaluate(() => JSON.parse(sessionStorage.getItem('cs_buddy_s')).n.pgCompare)) === undefined);
    await fire({ ev: 'compare', n: 1 }); await pg.waitForTimeout(300);
    check('Quiet Mode still acknowledges the visitor\'s own action', (await state()) === 'nod');
    await ctx.close();
    const nf = await newPage(br, null);
    await nf.pg.goto(B + '/definitely-not-a-page'); await nf.pg.waitForSelector('.sb-char');
    await nf.pg.waitForFunction(() => { const b = document.querySelector('[data-sb-bubble]'); return !b.hidden && /wandered off/.test(b.textContent); }, null, { timeout: 8000 });
    check('a 404 page gets a friendly shrug and line', true);
    await nf.ctx.close();
  });
  /* ---- Scholar Buddy: floating companion that opens the existing Scholar AI ---- */
  await T('scholar buddy', async () => {
    const { ctx, pg } = await newPage(br, null);
    await pg.goto(B + '/');
    await pg.waitForSelector('[data-sb]');
    const box = await pg.locator('.sb').boundingBox();
    check('buddy starts at the bottom-left on the homepage', box && box.x < 40 && box.y > 900 - 200 && await pg.locator('.sb-char').isVisible(), JSON.stringify(box));
    check('buddy link points at the existing Scholar AI page', (await pg.getAttribute('[data-sb-open]', 'href')) === '/scholarship-matcher/assistant');
    await pg.waitForSelector('[data-sb-bubble]:not([hidden])', { timeout: 5000 });
    const msg = await pg.innerText('[data-sb-bubble]');
    check('welcome message appears and is one of the set', msg.length > 8, msg);
    check('welcome wave is playing', (await pg.getAttribute('[data-sb]', 'data-state')) === 'wave');
    await pg.waitForSelector('[data-sb-bubble][hidden]', { state: 'attached', timeout: 9000 });
    check('welcome bubble hides by itself', true);
    await pg.reload(); await pg.waitForTimeout(2600);
    check('welcome is not repeated in the same visit', await pg.locator('[data-sb-bubble][hidden]').count() === 1);
    /* the Playground opens from the sparkle button only; Quiet Mode lives inside it */
    await pg.evaluate(() => { const l = document.querySelector('[data-sb-open]'); l.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 7, pointerType: 'touch', button: 0 })); });
    await pg.waitForTimeout(1100);
    check('holding the Buddy no longer opens the Playground', await pg.locator('[data-sb-menu]').isHidden());
    await pg.evaluate(() => document.querySelector('[data-sb-open]').dispatchEvent(new PointerEvent('pointercancel', { bubbles: true, pointerId: 7 })));
    await pg.hover('.sb-char');
    check('the sparkle button opens the Playground menu', await pg.locator('[data-sb-menu]').isHidden() && (await pg.click('[data-sb-fun]'), await pg.locator('[data-sb-menu]').isVisible()) && (await pg.getAttribute('[data-sb-fun]', 'aria-expanded')) === 'true');
    check('the menu offers the ten Playground actions', await pg.locator('[data-sb-act]').count() === 10);
    await pg.keyboard.press('Escape');
    check('Escape closes the menu', await pg.locator('[data-sb-menu]').isHidden());
    await pg.click('[data-sb-fun]'); await pg.click('[data-sb-quiet]');
    check('Quiet Mode switch works and is remembered', (await pg.getAttribute('[data-sb-quiet]', 'aria-checked')) === 'true' && (await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_buddy')).quiet)) === true);
    await pg.click('[data-sb-quiet]');
    check('Quiet Mode can be switched off again', (await pg.getAttribute('[data-sb-quiet]', 'aria-checked')) === 'false');
    await pg.click('[data-sb-act="peekaboo"]');
    await pg.waitForFunction(() => document.querySelector('[data-sb]').getAttribute('data-state') === 'peekaboo', null, { timeout: 8000 });
    check('a Playground action plays and the menu closes', await pg.locator('[data-sb-menu]').isHidden() && !/assistant/.test(pg.url()));
    await pg.waitForFunction(() => document.querySelector('[data-sb]').getAttribute('data-state') === 'idle', null, { timeout: 15000 });
    check('the Buddy returns to rest afterwards', true);
    /* a drag moves it and does not open Scholar AI */
    const b = await pg.locator('.sb-char').boundingBox();
    await pg.mouse.move(b.x + b.width / 2, b.y + b.height / 2); await pg.mouse.down();
    await pg.mouse.move(b.x + 300, b.y - 250, { steps: 12 }); await pg.mouse.up();
    await pg.waitForTimeout(150);
    const moved = await pg.locator('.sb').boundingBox();
    check('dragging moves the buddy', Math.abs(moved.x - box.x) > 200 && Math.abs(moved.y - box.y) > 150, JSON.stringify(moved));
    check('dragging did not open Scholar AI', !/assistant/.test(pg.url()));
    const st = await pg.evaluate(() => JSON.parse(localStorage.getItem('cs_buddy')));
    check('position is saved', st && typeof st.fx === 'number' && typeof st.fy === 'number');
    await pg.reload(); await pg.waitForSelector('[data-sb]');
    const again = await pg.locator('.sb').boundingBox();
    check('position is restored after refresh', Math.abs(again.x - moved.x) < 3 && Math.abs(again.y - moved.y) < 3, JSON.stringify([moved, again]));
    /* dragging past the edge stays inside the viewport */
    const c = await pg.locator('.sb-char').boundingBox();
    await pg.mouse.move(c.x + 20, c.y + 20); await pg.mouse.down(); await pg.mouse.move(-500, -500, { steps: 8 }); await pg.mouse.up();
    const edge = await pg.locator('.sb').boundingBox();
    check('buddy stays inside the viewport', edge.x >= 0 && edge.y >= 0);
    await pg.setViewportSize({ width: 600, height: 700 }); await pg.waitForTimeout(150);
    const small = await pg.locator('.sb').boundingBox();
    check('buddy is re-fitted when the window shrinks', small.x + small.width <= 600 && small.y + small.height <= 700, JSON.stringify(small));
    await pg.setViewportSize({ width: 1280, height: 900 });
    /* hide and restore */
    await pg.hover('.sb-char'); await pg.click('[data-sb-min]');
    check('hide works', !(await pg.locator('.sb').isVisible()) && await pg.locator('[data-sb-restore]').isVisible());
    await pg.reload(); await pg.waitForSelector('[data-sb-restore]');
    check('hidden stays hidden after refresh', !(await pg.locator('.sb').isVisible()) && await pg.locator('[data-sb-restore]').isVisible());
    await pg.click('[data-sb-restore]');
    check('restore brings it back', await pg.locator('.sb').isVisible());
    /* a plain click opens the existing Scholar AI */
    await pg.evaluate(() => localStorage.removeItem('cs_buddy'));
    await pg.reload(); await pg.waitForSelector('.sb-char');
    await Promise.all([pg.waitForURL('**/scholarship-matcher/assistant'), pg.click('.sb-char')]);
    check('a click opens Scholar AI', true);
    check('Scholar AI page has its own chat and no second buddy', await pg.locator('[data-ai]').count() === 1 && await pg.locator('[data-sb]').count() === 0);
    /* a mood request from another script */
    await pg.goto(B + '/'); await pg.waitForSelector('.sb-char');
    await pg.evaluate(() => document.dispatchEvent(new CustomEvent('cs-buddy', { detail: 'celebrate' })));
    check('celebration can be requested', (await pg.getAttribute('[data-sb]', 'data-state')) === 'excited');
    check('no policy violations or console errors from the buddy', (await pg.evaluate(() => window.__csp)).length === 0);
    await ctx.close();
    /* touch: a drag moves it, a tap opens Scholar AI */
    const m = await br.newContext({ viewport: { width: 390, height: 780 }, hasTouch: true, isMobile: true });
    const mp = await m.newPage(); await mp.goto(B + '/scholarship-matcher/discover');
    await mp.waitForSelector('.sb-char');
    const cb = await mp.locator('[data-cookie-bar]').boundingBox(), cbuddy = await mp.locator('.sb').boundingBox();
    check('the cookie banner is never covered by the buddy', !cb || cbuddy.y + cbuddy.height <= cb.y + 1, JSON.stringify([cb, cbuddy]));
    await mp.evaluate(() => { localStorage.setItem('cs_consent_v2', JSON.stringify({ v: 2, t: Date.now(), analytics: false, ads: false })); }); await mp.reload(); await mp.waitForSelector('.sb-char');
    const mb = await mp.locator('.sb').boundingBox(), bar = await mp.locator('.dc-bottom').boundingBox();
    check('on a phone the buddy sits above the bottom bar', !bar || mb.y + mb.height <= bar.y + 1, JSON.stringify([mb, bar]));
    check('on a phone the buddy starts at the left', mb.x < 30, JSON.stringify(mb));
    const cdp = await m.newCDPSession(mp), cx = mb.x + mb.width / 2, cy = mb.y + mb.height / 2;
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: cx, y: cy }] });
    for (let i = 1; i <= 8; i++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: cx + i * 25, y: cy - i * 30 }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await mp.waitForTimeout(200);
    const mm = await mp.locator('.sb').boundingBox();
    check('touch drag moves the buddy and stays on screen', mm.x > mb.x + 100 && mm.x >= 0 && mm.y >= 0 && !/assistant/.test(mp.url()), JSON.stringify([mb, mm]));
    check('page did not scroll while dragging', (await mp.evaluate(() => window.scrollY)) === 0);
    await m.close();
    const t = await br.newContext({ viewport: { width: 390, height: 780 }, hasTouch: true, isMobile: true });
    const tp = await t.newPage(); await tp.addInitScript(() => localStorage.setItem('cs_consent_v2', JSON.stringify({ v: 2, t: Date.now(), analytics: false, ads: false })));
    await tp.goto(B + '/scholarship-matcher/discover'); await tp.waitForSelector('.sb-char');
    await tp.tap('.sb-char'); await tp.waitForURL('**/scholarship-matcher/assistant', { timeout: 8000 });
    check('a tap opens Scholar AI on a phone', true);
    await t.close();
    /* reduced motion: still visible, nothing keeps animating */
    const r = await br.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' });
    const rp = await r.newPage(); await rp.goto(B + '/'); await rp.waitForSelector('.sb-char');
    check('reduced motion: no float animation', (await rp.evaluate(() => getComputedStyle(document.querySelector('#sb-float')).animationName)) === 'none');
    check('reduced motion: buddy still usable', await rp.locator('.sb-char').isVisible());
    await r.close();
  });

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
    check('site menu opens on mobile and links to the Matcher', await pg.locator('#sidebar a[href="/scholarship-matcher/discover"]').first().isVisible());
    await pg.click('.sb-close');
    await pg.goto(B + '/scholarship-matcher/assistant'); await pg.click('[data-open-side]'); await pg.waitForTimeout(400);
    check('conversation drawer opens on mobile', await pg.locator('#ai-side [data-new]').isVisible() && await pg.evaluate(() => document.querySelector('.ai-app').classList.contains('side-open')));
    await pg.locator('#ai-side [data-new]').click(); await pg.waitForTimeout(500);
    check('drawer closes after New Chat', !(await pg.evaluate(() => document.querySelector('.ai-app').classList.contains('side-open'))));
    await pg.goto(B + '/scholarship-matcher/discover/profile');
    check('profile form fits a phone screen', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await ctx.close();
  });

  /* ---- overflow on every new page at seven widths */
  await T('overflow', async () => {
    const { ctx, pg } = await newPage(br, PROFILES.pk); const over = {};
    for (const w of [360, 390, 430, 768, 1024, 1280, 1440]) {
      await pg.setViewportSize({ width: w, height: 800 });
      for (const p of ['/scholarship-matcher', '/scholarship-matcher/discover', '/scholarship-matcher/discover/profile', '/scholarship-matcher/discover/saved', '/scholarship-matcher/discover/compare', '/scholarship-matcher/discover/alerts', '/scholarship-matcher/assistant', '/scholarship-matcher/discover/1', '/']) {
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
