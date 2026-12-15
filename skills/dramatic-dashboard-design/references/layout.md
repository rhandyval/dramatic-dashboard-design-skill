# Layout: one screen, no scroll

A wallboard is looked at, not scrolled. On a landscape screen of at least
1100 × 600 the whole board fits the viewport. Below that size it stacks and
scrolls like a normal page.

## The zone map

Read the board top to bottom like a sentence: how bad is it → where is it → how is it changing → what is behind it.

```
┌ header: ● TITLE · source · [24h 7d 30d] · Demo · updated 08:41 ─ refresh line ┐
├ hero (4/12) ─────────────┬ 5 KPI tiles (8/12) ─────────────────────────────────┤  answer
├ main chart (5/12) ───────┬ trend (4/12) ──────────┬ live feed (3/12) ───────────┤  where + when
├ stage strip / lanes (12/12) ───────────────────────────────────────────────────┤  how far
└ ranking (4/12) ──────────┴ ranking (4/12) ────────┴ ranking (4/12) ─────────────┘  who / what
```

```css
.board {
  display: grid; gap: clamp(8px, 1.1vh, 14px);
  grid-template-columns: repeat(12, minmax(0, 1fr));
  grid-template-areas:
    'gg gg gg gg gg gg gg gg gg gg gg gg'
    'am am am am am tl tl tl tl fd fd fd'
    'st st st st st st st st st st st st'
    'r1 r1 r1 r1 r2 r2 r2 r2 r3 r3 r3 r3';
}
@media (min-width: 1100px) and (min-height: 600px) and (orientation: landscape) {
  body { height: 100vh; height: 100dvh; overflow: hidden; }
  .app { height: 100dvh; display: flex; flex-direction: column; overflow: hidden; }
  .board { flex: 1 1 auto; min-height: 0; grid-template-rows: auto minmax(0, 1.5fr) auto minmax(0, 1fr); }
}
@media (max-width: 1100px) { /* 2 columns: main chart full width, trend + feed side by side, rankings 1 + 2 */ }
@media (max-width: 700px)  { /* 1 column, tiles 2 per row, stage strip wraps 4 per row */ }
```

**An alarm banner** (see `motion.md`) goes between the header and the hero row
as its own `auto` grid row, so the rows below shrink to make room and the board
still fits one screen. Render it before any panel that measures itself (treemap,
whole-row lists), or have those panels re-measure on their own size change with
a `ResizeObserver`, as the starter does.

Use 3–6 zones, 6–10 panels and 4–6 tiles (5 is typical). With more than that,
split into tabs (see "Tabs" below) rather than shrinking everything.

## Boards that span several domains

An ops wallboard often covers several areas, such as incidents, the service desk
and backups.

- **One hero, still.** Give it to the domain whose failure costs most right now,
  or to the one question the board answers. The other domains get tiles, not a
  second hero.
- **Group the tiles by domain** with a small mono label above each group
  ("SERVICE DESK", "BACKUP · 24 H"), for example 3 + 3.
- **Each panel states its own scope.** Some figures are "now" (the backlog),
  some follow the range chips, and some have a fixed window ("last 24 h"). Label
  the range chips with what they apply to, and print each panel's scope in its
  sub line. Never let one chip change some numbers silently and not others.
- **Cross-domain links pay off in the detail.** An incident's record links to the
  backups of its host, and a failed job links to open incidents on its host.

## Rules that make one-screen work

- **`min-width: 0; min-height: 0`** on every grid and flex child. Without it, one long
  label pushes a column wider than the screen and the grid overflows.
- **Flexible rows get `minmax(0, Nfr)`.** Content rows (hero, stage strip) are `auto`.
- **Panels are flex columns.** The chart body has `flex: 1 1 auto; min-height: 0` and
  draws to whatever height it gets: measure `clientWidth`/`clientHeight` and
  redraw on resize (debounce 150 ms).
- **Lists show only rows that fit whole.** Hide the rows that would be cut. The panel's
  Details window has the rest.
- **Long text clamps.** Use `white-space: nowrap; text-overflow: ellipsis` for single
  lines and `-webkit-line-clamp: 2` for labels. Put the full text in the `title`.
- **Sizes scale with height.** Write type and padding as `clamp(min, Nvh, max)`. A 1080p
  TV and a 1512 × 800 laptop then show the same composition.
- **Never use horizontal scroll** on the board itself.

## Screens to check

| Size | What it stands for | Expectation |
|---|---|---|
| 1512 × 800 | 14" laptop at 100 % zoom: what people actually review on | one screen, nothing clipped |
| 1366 × 768 | small laptop | one screen |
| 1920 × 1080 | wallboard / TV | one screen, nothing tiny |
| 390 × 844 | phone | stacked, scrolls, still usable |

`python3 scripts/shoot.py board.html --check` takes screenshots at all four sizes
and reports overflow, overlap and JS errors.

Wallboards often run on a Linux TV stick or kiosk that has none of your fonts, so
the HUD numbers fall back to a much wider face. Run the check once more with
`--wide-fonts` (it swaps the `--hud` and `--ui` tokens for Verdana) and make the
board survive it: big numbers shrink to fit their box (`fitNum` in the starter),
banners and chip rows wrap on phones, and nothing is pushed off screen.

## Wallboard navigation

- **The menu is a drawer, closed by default.** ☰ opens it over the page; it never
  pushes the board aside. After 60 s without pointer, key or touch activity it
  closes by itself, so the screen returns to a full-screen board. Do not keep its
  open state in localStorage: a TV must always boot to the full board.
- **Tabs for depth, board first.** When there is more to show (for example
  Monitoring · Service desk · Backup A · Backup B), the first tab is the dramatic
  one-screen board and the others are detailed pages. Remember the last tab
  chosen, but deep links always land where they point.
- **Embedding a board in another board.** Use an iframe with `?embed=1`, which hides the
  board's own chrome. Give the frame a virtual viewport of at least 1200 × 700 that is
  scaled to its cell, so the inner board keeps its one-screen layout. Build the
  frame once and never move it in the DOM, because moving an iframe reloads it.

## Density (optional)

Some users want "the 75 % look" by default: more on screen without pressing
browser zoom. An app-wide option:

- On windows ≥ 1400 px, set `html { zoom: .75 }` and `--uz: .75`.
- Write every viewport length as `calc(Nvh / var(--uz, 1))`, because zoom scales vh.
- Divide pointer coordinates written into styles by the zoom factor.
- Offer a "75 % | 100 %" switch; a TV wall usually wants 100 %.

Only do this when the user asks. It touches every viewport length.
