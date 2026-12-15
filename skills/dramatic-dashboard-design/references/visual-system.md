# Visual system: tokens, type, components

The look is a dark operations room: deep navy, cards like instrument panels,
condensed display numbers and monospace labels. Colour carries meaning; it is
not used to decorate.

## Tokens

```css
:root {
  --bg: #060d18; --bg-2: #0a1424;                 /* page: radial bg-2 at top → bg */
  --panel: rgba(10, 19, 33, .88);                 /* every card */
  --line: rgba(120, 170, 220, .14);               /* card borders, grid lines */
  --line-2: rgba(120, 170, 220, .26);             /* hover borders, tracks */
  --text: #e6f0fa; --dim: #8195aa; --faint: #56697d;
  --ok: #2fe6a6;   /* good / resolved / healthy */
  --in: #22d3ee;   /* info / accent / interaction / focus */
  --vi: #a78bfa;   /* secondary series */
  --p1: #ff4d5e;   /* critical: act now. The only red */
  --p2: #ff7a1a;   /* high */
  --p3: #f5b13a;   /* medium / warning */
  --p4: #5b8def;   /* low */
  --hud: 'Chakra Petch', 'DIN Alternate', 'Bahnschrift', 'Roboto Condensed', 'Arial Narrow', system-ui, sans-serif;
  --ui: Inter, 'SF Pro Text', 'Segoe UI', system-ui, sans-serif;
  --mono: ui-monospace, 'SF Mono', Menlo, Consolas, monospace;
}
```

Colour rules:

- **Red is for "act now".** It belongs only to the critical state, such as P1, down
  or failed. Where nothing critical exists, the board contains no red. When the
  board shows capability or coverage (for example detection coverage or backup
  coverage), gaps are grey ("not covered") or amber ("silent"), never red. If the
  user says "no red", remove it everywhere, including in the aurora.
- **Zero is grey.** A legend swatch, chip or segment whose count is 0 uses
  `--faint`, not its status colour. A board with no P1 shows no red swatch either.
- **Neutral when there is no status.** A KPI with no good or bad reading (orders,
  sessions) shows its number in `--text`, not in a status hue. Data marks with no
  status (ranking bars, treemap tiles of a non-priority split) take one neutral
  data hue, usually a muted accent, never the P1–P4 hues.
- **Colour a change only when it is real.** Partial-day and small-sample
  comparisons swing by chance. A delta gets a status colour only beyond normal
  noise (for example two standard deviations of the same hour on past days);
  smaller deltas stay grey with their arrow. Otherwise the board cries wolf.
- **Status colours always come with a label** (a `P1` pill, the word `failed`).
  Colour is never the only signal.
- **One accent for interaction** (`--in`). It is used for focus rings, active chips,
  the hover state of Details and the refresh line.
- **Tints, not glows.** A coloured surface is `color-mix(in srgb, var(--c) 14%, transparent)`
  with an inset 1 px ring at 55 %.
- **Light theme?** Wallboards are dark by default. If you need light, keep the same
  semantic tokens and switch `--bg`, `--panel` and `--text`. Never invert the
  status hues.

## Type

| Role | Font | Size (scales with screen height) | Style |
|---|---|---|---|
| Hero number | `--hud` 700 | `clamp(1.8rem, min(6.4vh, 3.6vw), 4.2rem)` | tabular-nums, colour = state |
| Tile number | `--hud` 700 | `clamp(1.35rem, 4.3vh, 2.9rem)` | tabular-nums |
| Board title | `--hud` 700 | `clamp(.9rem, 1.9vh, 1.15rem)` | uppercase, letter-spacing .14em |
| Panel title | `--ui` 600 | `clamp(.74rem, 1.45vh, .9rem)` | sentence case |
| Kicker / label | `--mono` 600 | `clamp(.56rem, 1.08vh, .72rem)` | uppercase, letter-spacing .12–.14em, `--dim` |
| Meta / sub | `--mono` 500 | `clamp(.6rem, 1.12vh, .74rem)` | `--faint` |

- Every number that changes uses `font-variant-numeric: tabular-nums` so it does not jitter while it counts.
- Sizes use `vh` inside `clamp()`, so a TV and a laptop both fill the screen.
- Self-host display fonts (woff2 with `font-display: swap`). Never load them from a CDN on a wallboard.

## Components

**Board header.** It has:

- a pinging zone dot and the title in uppercase HUD type;
- the source in mono, `--dim`;
- range chips (24 h / 7 d / 30 d). A board that only shows "now" has no chips;
  it carries a scope label instead ("Now · events 24 h");
- a "Demo data" badge whenever the numbers are not real. It is amber in the
  starter; if amber means something on this board (silent, watch), make the
  badge neutral white;
- a timestamp on the right;
- a 2 px refresh line on the bottom border that fills over one poll interval.

**Hero card** (only one per board):

- a 3 px left accent bar in the state colour;
- a radial corner light at 7 %;
- a ring 58–112 px wide: a track at 7 % white and one segment per category, with a 2 px gap between segments.
  When the hero answers "are we on target?", the ring is progress to the target
  instead: its fill can still be split by category, with a tick where the value
  should be by now (pace). When the share sits near 100 %, a single sliver ring
  reads badly; use a double ring (outer: the share, inner: how the rest splits);
- a dashed halo that turns the other way every 60 s, and an orbit dot every 7 s;
- a kicker, the big number in the state colour, and a row of category chips (`■ P1 7`);
- the sheen;
- a black depth shadow.

**KPI tile.**

- A 2 px top accent in the tile colour, a mono uppercase key, and the HUD number in the tile colour.
- A sub line clamped to 2 lines that puts a figure in context, such as `18% of opened` or `3 per hour`.
- A 4 px share bar at the bottom.
- The most urgent tile gets a ping dot. A capability or coverage board has nothing urgent, so it has no ping dot on its tiles.

**Panel.**

- Radius 14 px, `--panel` fill and a 1 px `--line` border.
- The head row has a title, a mono sub (for example `13 kinds · 47 open`), and a `DETAILS ›` pill.
- The whole panel is clickable. Items inside it open their own details.

**Pill.** `P1`, `P2` and so on: mono 700, tinted fill and an inset ring in the priority colour.

**Feed row.** A 2 px left accent, pill, title, mono meta (host · ip) and age/state on the right. New rows flash once. The feed is a stream, so it may fade out at the bottom with `mask-image`. Ranked lists never fade: they end on a whole row.

**Ranking row.** Rank number, name with a mono sub, a bar on `scaleX(var(--w))` with a gradient from 45 % to 85 % of the colour, and the value in HUD type. Only whole rows are shown; never show a row cut in half.

**Hover affordance.** On hover the border goes to `--line-2`, tiles lift by `translateY(-1px)`, and a small chevron `›` fades in at the top right. There is no glow and no scale-up of the whole card.

**Focus.** `outline: 2px solid var(--in); outline-offset: 1px` on every clickable element.

## Language

Write the UI in the user's language (labels, kickers, empty states and the search
help) and format numbers for their locale. Keep technical identifiers as they
are, for example `T1110`, `P1`, host names and IPs.
