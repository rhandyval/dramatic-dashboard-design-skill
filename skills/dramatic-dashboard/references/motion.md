# Motion: what moves, how fast, and why

Motion is where the drama comes from. It also turns tacky fastest. Every moving
thing needs a job: show that the screen is live, show where to look, or show
that a number changed. If a motion has none of these jobs, remove it.

## The three tiers

| Tier | When it runs | Purpose | Budget |
|---|---|---|---|
| 1. Entrance | First view of a page or range, never on a refresh | The board assembles itself, so it feels built | Under 2.6 s in total, then remove the class |
| 2. Ambient | Always, slowly | The screen is alive even when the data is quiet | 6 to 10 different loops at most, each 6 s or longer (live pings 1.2–2 s) |
| 3. Data-driven | When the data says so | Point at what matters now | Spotlight, count-up, new-row flash, heat pulse |

"Not dramatic enough" means tier 2 or tier 3 is missing. Do not answer it with
glow. "Too much" means tier 2 is too fast or too crowded, or that glow crept
in. Slow it down and remove loops before you remove structure.

## Vocabulary (tested values)

| Name | Element | Keyframes / values | Duration | Tier |
|---|---|---|---|---|
| rise | panels, hero, tiles on entrance | `translateY(16px) scale(.985)` → none, opacity 0 → 1 | .7–.75 s `cubic-bezier(.2,.8,.2,1)`, tiles staggered 60 ms | 1 |
| grow | treemap tiles | `scale(.86)` → none | .7 s, stagger 60 ms from .3 s | 1 |
| slide-in | list rows, feed rows | `translateX(-12px)` → none | .5 s, stagger 45 ms from .35 s | 1 |
| draw | line charts | `pathLength="1"`, `stroke-dasharray:1`, `stroke-dashoffset:1` → 0 | 1.6 s `cubic-bezier(.4,0,.2,1)` after .5 s | 1 |
| fill | progress bars, ring segments | `scaleX(0)` → value via `transition: transform 1–1.2s` | 1–1.2 s | 1 and 3 |
| count-up | every big number | from the last shown value to the new one, ease-out cubic | 1.1 s | 3 |
| orbit | dot on the hero ring | `rotate(360deg)`, phase-locked | 7 s linear infinite | 2 |
| halo | dashed circle around the hero ring | `rotate(-360deg)`, `stroke-dasharray: 2 7`, opacity .2 | 60 s linear infinite reverse | 2 |
| sheen | hero card | 32 %-wide white gradient at 3 % opacity sweeps across | 9 s, 1.6 s delay; moves during the first 30 % of the cycle, then rests | 2 |
| scan | behind charts | 7 %-wide cyan band at 8 % opacity crosses the chart | 7 s linear infinite | 2 |
| run | stage/chain line | 12 %-wide gradient travels along a 2 px line | 5 s `cubic-bezier(.45,0,.55,1)` infinite | 2 |
| aurora | page background | two radial gradients at 5–6 % drift | 36 s ease-in-out infinite alternate | 2 |
| ping | "live" dots, zone dot | ring grows `scale(2.6)` and fades | 1.6–2 s ease-out infinite | 2 |
| blink | the word LIVE | `steps(2)` visibility | 1.2 s | 2 |
| refresh line | 2 px line under the header | `scaleX(0→1)` over exactly one poll interval | = poll interval | 2 |
| spotlight | the top 6 items of the main chart | adds `.is-spot` (a frame, not a glow) and reads the item out in a caption | 2.8–3.4 s per step; hover or focus holds it | 3 |
| rotate | a panel that shows several lists in turn | swaps the list (for example blind spots → sources → incidents), with a thin progress line under its tabs. Hover or focus holds it; under reduced motion it does not rotate by itself. Every tab is a button, and clicking the active tab opens its full list | 15 s | 3 |
| flash | a new feed row | slides in, then a tinted background fades out | .7 s in, 2.4 s fade | 3 |
| heat pulse | an active stage node | `scale(1.08)`, faster when hotter: `calc(3.2s - var(--heat) * 1.2s)` | 2–3.2 s | 3 |
| alarm | a new critical item (P1, a site down) | a solid banner under the header with a `--p1` tint, a label and the item ("P1 · Ransomware behaviour on files-01"), a ping dot, and a click that opens the record. It stays until the item is acknowledged or cleared. Acknowledge hides the items it lists; a new item brings the banner back. For a threshold or silence alarm (decline rate over 5 %, no orders for 20 min) the items are the records behind it (the declined payments) or the episode's start time Mixed items get counts by kind ("2 major outages · 2 feeders over rating"). Render it before anything measures layout, because it changes the board's height | banner slides in .5 s; ping 1.6 s | 3 |

The alarm is the loudest thing a board does, and it is still flat. It has no
glow, no flashing screen edges, no red wash over the header and no shaking. If
several criticals arrive at once, show one banner that reads "3 new P1". Do not
stack banners.

The keyframes are in `templates/board.html`. Copy them from there.

## Rules that keep motion calm

1. **One entrance per view.** Add `.is-enter` to the board on the first render of a
   page or range and remove it after about 2.6 s. A poll refresh re-renders the data
   without replaying the entrance, so numbers count and bars transition instead.
2. **Count from what was shown.** Keep the last value shown for each number. A
   refresh counts from 41 to 47, not from 0 to 47. If rAF is throttled (background
   tab, kiosk browser, headless capture), a `setTimeout(dur + 150)` guard sets the
   final value anyway. A screenshot must never catch a number halfway.
3. **Phase-lock the loops you re-create.** If a render rebuilds a spinning element,
   set `animation-delay: -(Date.now() % period)ms` so it continues from the angle
   it had. Without this it jumps back to zero every refresh.
4. **No loop faster than 1 s.** Loops under 1 s read as nervous. Pings and blinks
   run at 1.2–2 s and everything ambient at 6 s or more.
5. **Animate transform and opacity only.** Use `scaleX` for bars, `translate` for
   bands and `rotate` for orbits. Never animate width, height, top or left on many
   elements. The `run` band animating `left` is fine because there is only one.
6. **Pause in a hidden tab.** On `visibilitychange` with `document.hidden`, stop
   polling, the spotlight and streams. When the tab is visible again, refresh once
   and resume. CSS loops can keep running because the browser parks them.
7. **Reduced motion is a full mode, not a footnote.** Under
   `prefers-reduced-motion: reduce`:
   - stop every animation and transition;
   - hide the decorative bands (sheen, scan, run);
   - count-up sets the value directly;
   - the spotlight does not walk on its own, but hover still works;
   - the refresh line shows as a static faint line.

   Check this mode with `shoot.py --still`.
8. **Motion follows meaning.** Hot stages pulse and quiet ones do not. A P1 tile
   gets the ping dot and a P4 tile does not. When everything moves equally,
   nothing stands out.

## Forbidden (the "neon" list)

These are what users mean by "too glowing", "tacky" or "too much":

- `text-shadow` glows on numbers or titles;
- `filter: drop-shadow()` or `blur()` halos on bars, lines or icons;
- coloured `box-shadow` glows such as `0 0 14px var(--c)`, including pulsing ones in keyframes;
- running sparks or comets along every line;
- glowing bars, neon outlines, gradient-filled titles;
- scanlines over the whole page, CRT effects, glitch text;
- red pulsing on anything that is not a real, current alarm.

Use these instead:

- a 3 px left accent bar (hero) or a 2 px top accent (tiles);
- a 1 px frame in the item's colour for highlight and spotlight;
- a tinted fill made with `color-mix(in srgb, var(--c) 14%, transparent)`;
- black depth shadows such as `0 24px 60px -30px rgba(0,0,0,.9)`;
- a 3 %-opacity sheen.

`drama_audit.py` reports everything in the forbidden list.
