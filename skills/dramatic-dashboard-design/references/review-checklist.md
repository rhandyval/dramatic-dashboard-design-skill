# Review checklist: before you show it

Run the tools, then look at the screenshots yourself. Passing the audit is
necessary but not sufficient.

## 1. Tools

```bash
python3 scripts/drama_audit.py path/to/board.html          # or the CSS/JS folders
python3 scripts/shoot.py path/to/board.html --check        # 1512x800, 1366x768, 1920x1080, 390x844
python3 scripts/shoot.py path/to/board.html --check --still --sizes 1512x800   # reduced-motion mode
python3 scripts/shoot.py path/to/board.html --check --soak 60 --sizes 1512x800  # numbers stay true for a minute
python3 scripts/shoot.py path/to/board.html --check --wide-fonts --sizes 1366x768,390x844  # a TV box without your fonts
```

`shoot.py` takes a file or a URL (a running app works), sets exact viewports
through the DevTools protocol, and with `--check` reports:

- horizontal overflow, and a scroll on one-screen sizes;
- overlapping sibling cards;
- positioned content spilling out of its box, for example a chart laid out
  before its row was final, which covers the caption under it;
- text cut off sideways by a box with `overflow: hidden` and no ellipsis
  ("$2…" in a thin tile);
- JS errors;
- `[object …]`, `NaN` or `undefined` on screen;
- `Board.selfTest()` mismatches. `--soak N` repeats this for N seconds.

`--check` looks at what is on screen, so it does not see inside a closed detail
window. Run it once per detail kind through a deep link as well:
`shoot.py "board.html#open=p1&q=-resolved" --check --sizes 1512x800`.

What `drama_audit.py` reports:

| Code | Severity | Meaning |
|---|---|---|
| NEON_TEXT | error | text-shadow glow |
| NEON_FILTER | error | `drop-shadow()` / `blur()` filter halo |
| NEON_BOX | error | coloured box-shadow glow, including inside keyframes |
| NO_REDUCED_MOTION | error | animations with no `prefers-reduced-motion` path |
| FRANTIC_LOOP | warn | infinite loop faster than 1 s |
| LOOP_BUDGET | warn | more than 12 different infinite animations |
| NO_VISIBILITY_PAUSE | warn | timers that ignore `visibilitychange` |
| RED_OVERUSE | warn | more than 12 red colour literals |
| NO_FOCUS_VISIBLE | warn | clickable elements without a focus style |
| RADAR | warn | radar/polar chart present |
| EXTERNAL_REQUEST | warn | CDN fonts/scripts (wallboards run offline or behind a CSP) |
| NO_VIEWPORT | warn | no viewport meta |
| NO_ONE_SCREEN | info | no 100dvh + overflow hidden container found |
| NO_TABULAR_NUMS | info | numbers will jitter while counting |

## 2. Look at every screenshot

Open the PNGs and check:

- [ ] At 1512 × 800 the board fits one screen. Nothing is clipped, overlapping, or showing
      `[object …]`, `NaN`, `undefined` or `null`.
- [ ] The hero is the first thing the eye lands on, and its number matches its parts
      (P1 + P2 + P3 + P4 = total).
- [ ] No number was caught mid-count. If one was, add the count-up fallback.
- [ ] Labels are not cut mid-word where it matters, and every ellipsis has a `title`.
- [ ] Lists end on a whole row.
- [ ] Red appears only where something is critical.
- [ ] At 390 px the board stacks in a sensible reading order and the tiles are 2 per row.
- [ ] The `--still` screenshot shows final values with no half-drawn lines.

## 3. Click through (in a real browser)

- [ ] Every hero, tile, panel, chart bucket, treemap tile, stage and row opens details.
- [ ] Search works: a plain word, `field:value`, `-exclude`, an IP or CIDR, and "a phrase".
- [ ] A result opens its record. The record's related links open lists.
- [ ] Breadcrumbs go back. Esc goes back, then closes. Focus returns to the card.
- [ ] The card number equals the detail total for every number on screen (`Board.selfTest()`),
      and it still does after a minute of live updates (`--soak 60`).
- [ ] The keyboard alone can reach and open every card.

## 4. Live behaviour

- [ ] Changing range replays the entrance once. A poll refresh does not replay it: numbers count from their old values.
- [ ] The refresh line lasts exactly one poll interval.
- [ ] Leave the tab for a minute and come back. Polling resumed, nothing piled up, and there is no burst of animations.
- [ ] Leave it open for 10 minutes. Memory is flat (no growing lists of timers or DOM).
- [ ] The spotlight pauses on hover and while the detail window is open.

## 5. Honesty

- [ ] Demo or sample numbers carry a visible "Demo data" badge.
- [ ] Demo events arrive (or states change) at the same rate the history shows. A stream faster than its own history is a lie about the data.
- [ ] Empty and error states say what happened ("Source unreachable since 08:41").
- [ ] Every number's scope is stated (range, filter) in the panel sub line or kicker.

## 6. Present it

Show the user:

- the 1512 × 800 screenshot, with the others linked;
- one or two sentences on what moves and why;
- what you chose not to do (for example "no radar: the treemap answers 'what is it made of' faster").

Then ask what to change. When the user's feedback is about calibration ("more",
"less", "too neon", "no red"), use the calibration table in SKILL.md.
