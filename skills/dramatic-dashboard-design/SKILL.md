---
name: dramatic-dashboard-design
description: Use when designing, building, restyling or reviewing a dashboard, wallboard, NOC/SOC/ops screen, KPI or monitoring board, big-screen status display or one-page summary that should look dramatic, alive, impressive or "cool", and when feedback on one says it is flat, boring, static, not dramatic enough, too much, too neon or glowing, tacky, too red, does not fit the screen, or that its cards should be clickable with searchable details. Applies to plain HTML/CSS/JS and to React, Vue, Svelte or server-rendered pages.
---

# Dramatic Dashboard Design

A dramatic dashboard tells its story in one glance from across the room, and
everyone who walks up to it can click into the numbers. Drama comes from
**hierarchy, composition and calm, meaningful motion**. Neon glow, flicker,
spinning radars and red everywhere are what make it look cheap. This skill is
about the line between the two, and it includes the tools to check which side
of it you are on.

Reply in the user's language and write the UI in the user's language.

## The contract

Every board, every time:

1. **One screen, no scroll** on a landscape display of 1100 × 600 or larger. Check it at
   1512 × 800 (14" laptop), 1366 × 768 and 1920 × 1080. Below 1100 px it stacks and scrolls.
2. **One hero.** One big answer: a ring with segments and a big number. KPI tiles carry
   the next 4–6 figures. Panels hold everything else.
3. **The visual follows the data.** Use a treemap for composition, lines for change, bars
   for rankings, a stage strip or lanes for progress, a feed for events. Use no radar,
   polar chart or decorative gauge unless the user asks for one.
4. **Motion in three tiers, within budget.** The entrance plays once per view. Ambient loops
   run at 6 s or slower (live pings 1.2–2 s), with at most about 10 different loops. Data-driven
   motion includes the spotlight, count-up, new-row flash and heat pulse.
5. **No neon.** That means no text glow, no `drop-shadow`/`blur` halos, no coloured glow
   shadows and no sparks. Highlight with a frame, a tint or an accent bar.
6. **Red means "act now".** Use it only for the critical state, never for decoration. If
   nothing is critical, the board has no red.
7. **Every number opens.** A card opens a detail window. The window can be searched with
   words, `field:value`, `-exclude`, IP/CIDR or `"phrases"`. A result opens its record.
   **The card number equals the detail total, and this is tested.**
8. **True or labelled.** Show real data, an honest empty or error state, or a visible
   "Demo data" badge. Every number states its scope (range, filter).
9. **Respect the viewer.** Under `prefers-reduced-motion` the board shows final values with
   no animation. In a hidden tab, polling and the spotlight pause. Clickable elements have
   keyboard focus styles. There are no CDN requests.
10. **Look before you show.** Run the audit and the screenshots, then open the PNGs yourself.

## Workflow

### 1. Brief
Get these, asking at most three questions and stating assumptions for the rest:

- the **one question** the screen answers (for example "Are we under attack right now?");
- **where it runs** (TV wall, laptop or both) and the refresh interval;
- **the data** (source, shape, volume) and what counts as **critical**, which is the only thing that will be red;
- the **language** of the UI.

If the board goes into an existing app, read its styles, components and data
endpoints first. Build in its stack, and reuse its tokens when the user points
to a page they like ("make it like that one").

### 2. Compose
Draw the zone map as a comment before writing code. Use the layout in
`references/layout.md`:

- header;
- hero and tiles;
- the main chart, the trend and the feed;
- a stage strip;
- rankings.

Keep to 6–10 panels. If there is more to show, add tabs, with the board as the
first tab.

### 3. Choose visuals
Write one line per panel: *question → data shape → visual*. Use
`references/chart-choice.md`. Lead with what the viewer acts on (the attack, not
the country).

### 4. Build it true first
Start from `templates/board.html`:

- copy it;
- rename the domain;
- replace `DEMO` with your data adapter;
- keep the `VIEWS` pattern, with one predicate per card that serves both the card and its detail.

Get the numbers right and the layout fitting at 1512 × 800 **before** adding any
motion.

### 5. Add drama in tiers
Add motion from `references/motion.md` in this order:

1. entrance (rise, grow, draw);
2. ambient (orbit and halo on the hero, scan band on the trend, run along the stage line, refresh line, aurora);
3. data-driven (spotlight on the main chart with a caption, count-up from the last shown value, flash on new rows, heat pulse on hot stages).

Use the tokens and components in `references/visual-system.md`.

### 6. Wire the drill-down
Apply `references/drilldown.md` to every hero, tile, panel, chart element and row.
Register every number as you render it, and expose `window.Board.selfTest()` to
compare each one with its detail total. A live push re-renders every number, or none.

### 7. Verify
```bash
python3 scripts/drama_audit.py <board files>                 # no errors allowed
python3 scripts/shoot.py <board.html or URL> --check         # 4 sizes, exact viewports
python3 scripts/shoot.py <board.html or URL> --check --still --sizes 1512x800
python3 scripts/shoot.py <board.html or URL> --check --soak 60 --sizes 1512x800
python3 scripts/shoot.py <board.html or URL> --check --wide-fonts --sizes 1366x768,390x844
```
Open the screenshots and go through `references/review-checklist.md`. Fix, then
shoot again. "The code looks right" is not verification. Many layout bugs show
up only in pixels: overlapping cards, `[object HTMLElement]`, a number caught
mid-count, half-cut rows.

### 8. Present
Show the 1512 × 800 screenshot. Say in one or two sentences what moves and why,
and what you left out and why ("no radar: the treemap answers *what is it made
of* faster"). Then ask what to change.

## Calibration: turning feedback into changes

Users steer by feel. Each comment turns one dial; keep everything else that worked.

| They say | It means | Do | Don't |
|---|---|---|---|
| "not dramatic", "flat", "boring", "no movement", "static" | tier 2 or 3 is missing | Add orbit and halo on the hero, a scan band on the trend, the refresh line, the spotlight with a caption, count-up, and the entrance once | Add glow, speed loops up, or add a radar |
| "too much", "over the top", "tacky", "distracting" | too many or too fast loops, or glow crept in | Remove glow first, then slow loops to 6 s or more, then cut to the budget | Remove the meaningful motion (spotlight, count-up) |
| "too neon", "too glowing" | glow | Remove every text-shadow, drop-shadow and coloured box-shadow; use frames, tints and accent bars | Make the glow "subtler" |
| "don't use red" | red reads as danger here | Remove red and its neighbours (orange, the P1/P2 hues), including tints and backgrounds. Gaps become hatched grey and silent items amber. If amber now means "silent", the demo badge goes neutral and a second signal (noise, for example) takes violet | Keep "just a little" red |
| "not another radar", "tired of this chart" | visual fatigue | Replace it with the visual for the data shape | Restyle the same chart |
| "X doesn't matter, Y does" | wrong lead dimension | Lead with Y; X becomes a small attribute or goes away | Keep X as a panel |
| "make every card clickable" | the drill-down contract | Make every card open and be searchable, with results that open | Make only the obvious cards clickable |
| "it doesn't fit", "I have to scroll", "it overlaps on my laptop" | layout tested on the wrong screen | Re-check at 1512 × 800 and 1366 × 768 | Check only on a big monitor |
| "make it like page X" | they have a reference style | Copy X's tokens, components and motion exactly | Invent a new style |

Feedback swings ("more", then "less"). That is calibration, not contradiction.
Converge, and write down what was settled (for example "no glow, no red") so it
holds on the next board.

## Red flags: fix before showing

- `drama_audit.py` reports any `NEON_*` or `NO_REDUCED_MOTION` error.
- An infinite animation faster than 1 s, or more than about 12 different loops.
- A radar, polar chart or gauge that is there for the look.
- Red with nothing critical on screen.
- A number that does not open, or that opens a list with a different total, now or after a minute of live updates.
- A chart covering its own caption (it was laid out before its box was final; lay it out last and on resize).
- A scroll, an overlap or a half-cut row at 1512 × 800.
- `NaN`, `undefined`, `[object …]` or a mid-count number in a screenshot.
- Demo numbers without a "Demo data" badge.
- The entrance replays on every poll, or a spinning element jumps on re-render.
- Fonts or libraries from a CDN on a wallboard.

## Rationalizations

| Thought | Reality |
|---|---|
| "Glow is what makes it dramatic." | Glow makes it look cheap. Drama is hierarchy, contrast and slow motion with meaning. |
| "A radar looks right for security / ops." | It is hard to read and tiring to look at. Show the attack or the failure as bars, a treemap or lanes. |
| "Big screens are fine with a little scroll." | A wallboard is looked at, not scrolled. Below the fold means never seen. |
| "It fits on my monitor." | Reviewers use a 14" laptop at 1512 × 800. Shoot that size. |
| "Clickable details weren't asked for." | A number you cannot open feels broken, and the first question is always "which ones?". |
| "Tooltips and a data table cover the detail." | A tooltip tells you *how many*. The viewer's next question is *which ones*, and that needs a list they can search and open. |
| "A new P1 deserves one loud moment: glow the header red and flash the screen edges." | On a real ops floor, P1s come often, and theatrics either numb people or alarm them. An alarm is a solid red banner, a ping on the P1 tile and the new row flashing once, all without glow. |
| "Update every 2–3 s, or inflate the demo rate, so there is always movement." | Ambient motion keeps the screen alive. Data refreshes on its own honest interval (15–60 s, or a real stream), and demo rates match real ones. |
| "Faster animation feels more alive." | Under 1 s it feels nervous. Alive is slow and continuous. |
| "Reduced motion is an edge case." | It is an accessibility setting and a kiosk default. It costs one media query. |
| "The code is right; no need to look." | Layout bugs live in pixels. Open the screenshot. |
| "I'll make the numbers up so it looks full." | Fake numbers without a badge break trust in every real one. |

## Tools in this skill

| Path | What it does |
|---|---|
| `scripts/drama_audit.py` | Static audit of HTML/CSS/JS: neon, frantic or too many loops, no reduced motion, no visibility pause, red overuse, missing focus styles, radar, CDN requests, one-screen mode. `--json`, `--strict`. |
| `scripts/shoot.py` | Exact-viewport screenshots through the DevTools protocol, using the Chrome/Edge/Chromium already installed. `--check` reports overflow, overlaps, content spilling out of its box, text cut off sideways, JS errors, broken text and `Board.selfTest()`. `--soak N` keeps checking for N seconds; `--wide-fonts` renders as a Linux TV box without your fonts would. `--still`, `--scale 2`, `--full`, URL `#hash` deep links. |
| `templates/board.html` | A complete one-file starter: hero ring, tiles, treemap with spotlight, trend, live feed, stage strip, rankings, detail window with search and breadcrumbs, `VIEWS` predicates with every number registered for `selfTest`, an honest-rate demo stream, focus kept across re-renders, reduced-motion and hidden-tab handling, `#open=view&q=search` deep links. |

## Reference map

| Read | When |
|---|---|
| `references/layout.md` | composing the zones, one-screen CSS, breakpoints, drawer navigation, tabs, density |
| `references/chart-choice.md` | choosing each panel's visual; the treemap and line details |
| `references/motion.md` | adding or calibrating motion; the exact durations and easings; the forbidden list |
| `references/visual-system.md` | tokens, colour rules, type scale, hero/tile/panel/pill/feed components |
| `references/drilldown.md` | making every number open; the detail window; search syntax; parity tests |
| `references/review-checklist.md` | before showing anything; what each audit code means |
