# Scholar Buddy 3.0 (event-based)

Entertainment and personality only. The Buddy never calls Scholar AI, any provider or any API, and never reads profile or scholarship data. Tapping it follows a normal link to `/scholarship-matcher/assistant`.

## Files
- `app/templates/_buddy.html` – markup (character SVG, imaginary objects, Playground menu, glass overlay).
- `app/static/css/scholar-buddy.css` – layout, menu, rig styles. Default position is the bottom-left on every screen size.
- `app/static/js/scholar-buddy.js` – behaviour engine, dragging, bubble, Playground. Loaded on every page (about 17 KB).
- `app/static/js/scholar-buddy-fx.js` – the animations (10 moods plus world, object and self interactions). Downloaded on demand, never on first paint.

## Interactions
- **Tap / click** the Buddy: opens Scholar AI. **Drag**: moves it (position saved in `localStorage.cs_buddy`). **Shift+Arrows**: keyboard move.
- **Sparkle button** (top-left of the Buddy; the only way to open it, there is no long-press shortcut): opens the Buddy Playground. It is a separate control from the Scholar AI link.
- **Quiet Mode** (switch inside the Playground, default OFF, saved in `cs_buddy.quiet`): stops animations the Buddy starts on its own. Taps, drag, Playground, welcome and real reactions still work.

## Behaviour engine
Situation detector (events) → decision engine (`request`: priority user › context › reactive › auto, per-animation cooldowns, no repeat of the last three, half of all idle checks do nothing) → mood controller + animation controller (fx file).
- Real triggers: page open (welcome wave once per visit), click, drag start/release, shaking while dragging (dizzy), third drag within 10 s (funny angry), returning to the tab after 20 s, Discover finding matches (`cs-buddy` `celebrate` event), inactivity (30 s bored/stretch, 60 s sleep, any activity wakes it).
- Scrolling and mouse movement do not trigger animations (the eyes simply follow the pointer).
- Autonomous checks run every 30–60 s (45–75 s on phones). Long or wide animations are not started on their own on phones. Nothing runs while the tab is hidden, the menu is open, the user is typing, or reduced motion is on.
- Reduced motion: no autonomous animation, moods change the face only, movement animations are skipped (the Playground says so).
- On phones the Buddy and its animations treat the Discover bottom bar as the floor.

## Event-based behaviour (3.0)
The Buddy reacts by itself to meaningful moments. `scholar-buddy.js` holds one reaction table (`R`): event, animations to choose from, priority (4 major, 3 direct feedback, 2 section, 1 ambient), cooldown, per-tab cap and, for major moments only, a speech bubble.
- **Events** come from the page (`discover.js` dispatches `cs-buddy` with small facts: `save {n}`, `compare {n}`, `remind`, `appstatus {st}`, `elig {status}`, `matches {n}`, `search {count}`, `profile {pct}`, `error`) or from generic detectors in the Buddy (visit, section, `.ics` link, copy button, official apply link, Ctrl/Cmd+K, closing-soon label, 404, long article read to 50 %, return to the tab, wake from sleep). No personal data or scholarship content is read.
- **Gates**, in order: tab hidden, asleep, Quiet Mode, cooldown, per-tab cap, ambient spacing (3 min; showpieces 15 min), attention budget (**3 unprompted reactions per 5 minutes**; feedback to the visitor's own action is exempt but has its own cooldown), busy, reading guard (no visible reaction while scrolling, typing, selecting text or with a dialog open; important moments wait up to 8 s, others are dropped).
- **Speech bubbles** only for: welcome, welcome back, new matches, Congratulations (tracker: Accepted), "This one closes soon.", the 404 line and the short Rejected line (calm nod, no sad animation). Everything else is a face or a gesture.
- **Idle**: 30 s one subtle section-specific gesture; 45 s a stretch or sit about half of the time (at most every 10 min, never on reading pages); 60 s it falls asleep. No clock-based or fixed-interval reminders, no late-night greeting.
- **Never reacts to**: scrolling, mouse movement, ordinary clicks, typing, filters, pagination, cookie/theme controls, un-saving, an unchanged match count, Scholar AI or admin pages.
- Session counters and cooldowns live in `sessionStorage.cs_buddy_s`; the last visit time (for "welcome back" after 12 h) in `localStorage.cs_buddy.lv`. The Playground remains an optional extra.

## Update: real events only, no menu
- The Playground (sparkle button, menu, Quiet Mode switch) and the long-press shortcut were removed. There is nothing to click to make the Buddy animate.
- The random idle gestures, showpieces and ambient timers were removed too. The Buddy only reacts to real activity: the events above, dragging it, and fast pointer approach. After 60 s without any activity it falls asleep and stretches when the visitor returns.
- Tapping the Buddy still opens Scholar AI; the hide button and Shift+Arrow movement remain. An old stored `quiet` flag is cleared automatically.
