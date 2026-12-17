# Scholar Buddy 2.0

Entertainment and personality only. The Buddy never calls Scholar AI, any provider or any API, and never reads profile or scholarship data. Tapping it follows a normal link to `/scholarship-matcher/assistant`.

## Files
- `app/templates/_buddy.html` – markup (character SVG, imaginary objects, Playground menu, glass overlay).
- `app/static/css/scholar-buddy.css` – layout, menu, rig styles. Default position is the bottom-left on every screen size.
- `app/static/js/scholar-buddy.js` – behaviour engine, dragging, bubble, Playground. Loaded on every page (about 17 KB).
- `app/static/js/scholar-buddy-fx.js` – the animations (10 moods plus world, object and self interactions). Downloaded on demand, never on first paint.

## Interactions
- **Tap / click** the Buddy: opens Scholar AI. **Drag**: moves it (position saved in `localStorage.cs_buddy`). **Shift+Arrows**: keyboard move.
- **Sparkle button** (top-left of the Buddy; long-press is an optional shortcut): opens the Buddy Playground. It is a separate control from the Scholar AI link.
- **Quiet Mode** (switch inside the Playground, default OFF, saved in `cs_buddy.quiet`): stops animations the Buddy starts on its own. Taps, drag, Playground, welcome and real reactions still work.

## Behaviour engine
Situation detector (events) → decision engine (`request`: priority user › context › reactive › auto, per-animation cooldowns, no repeat of the last three, half of all idle checks do nothing) → mood controller + animation controller (fx file).
- Real triggers: page open (welcome wave once per visit), click, drag start/release, shaking while dragging (dizzy), third drag within 10 s (funny angry), returning to the tab after 20 s, Discover finding matches (`cs-buddy` `celebrate` event), inactivity (30 s bored/stretch, 60 s sleep, any activity wakes it).
- Scrolling and mouse movement do not trigger animations (the eyes simply follow the pointer).
- Autonomous checks run every 30–60 s (45–75 s on phones). Long or wide animations are not started on their own on phones. Nothing runs while the tab is hidden, the menu is open, the user is typing, or reduced motion is on.
- Reduced motion: no autonomous animation, moods change the face only, movement animations are skipped (the Playground says so).
- On phones the Buddy and its animations treat the Discover bottom bar as the floor.
