# Dramatic Dashboard Skill for Claude

[![Tests](https://github.com/rhandyval/dramatic-dashboard-skill/actions/workflows/test.yml/badge.svg)](https://github.com/rhandyval/dramatic-dashboard-skill/actions/workflows/test.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

A skill that teaches Claude to build **dramatic dashboards that stay tasteful**:
one-screen wallboards that feel alive, without neon glow, radar charts or numbers
you cannot open.

![The starter board at 1512 × 800](docs/images/board-1512x800.png)

"Make it dramatic" usually produces glowing numbers, a spinning radar, flickering
bars and a page that scrolls. This skill adds a contract and a feedback loop, and
both survived many rounds of "not dramatic enough" and "too much" on a real
operations dashboard.

| Without the skill | With the skill |
|---|---|
| ![Neon board](docs/images/before-neon-1512x800.png) | ![Detail window](docs/images/detail-1512x800.png) |
| glow on everything, radar, 0.4 s flicker, red for decoration | calm motion, flat accents, every number opens a searchable list |

## Examples

Each board below was built from a short brief with the skill loaded, then put
through the skill's own checks: a strict audit, screenshots at four sizes, and a
one-minute soak in which every number on screen must equal its detail total.
Every example is one HTML file with fictional demo data and no network requests,
so you can open it straight from a clone.

| | |
|---|---|
| [![Ops wallboard](docs/images/examples/ops-wallboard-1512x800.png)](examples/ops-wallboard/index.html) | [![Grid operations](docs/images/examples/grid-ops-1512x800.png)](examples/grid-ops/index.html) |
| **[Ops wallboard](examples/ops-wallboard/index.html)**: security incidents, the service desk and backup jobs on one screen. Tiles are grouped by domain, backups show as a lanes × hours status grid, and all 99 numbers open their records. | **[Grid operations](examples/grid-ops/index.html)**: an electricity distribution control room. A customers-with-supply hero, a flat "act now" banner with Acknowledge for overloaded feeders, load against forecast, and the restoration workflow. |
| [![Store pulse](docs/images/examples/store-pulse-1512x800.png)](examples/store-pulse/index.html) | [![Detection coverage](docs/images/examples/detection-coverage-1512x800.png)](examples/detection-coverage/index.html) |
| **[Store pulse](examples/store-pulse/index.html)**: an online shop's day. The hero ring tracks revenue against the daily target with a pace tick, changes are coloured only when they beat normal day-to-day noise, and red appears only when payments start failing (`#demo=declines`). | **[Detection coverage](examples/detection-coverage/index.html)**: SIEM rules mapped to MITRE ATT&CK, as proven, silent or missing per tactic. The brief said "no red", so gaps are hatched grey and silent rules amber. A capability board, so it has no live feed. |

To see them live on the web, enable GitHub Pages for this repository (Settings →
Pages → branch `main`, folder `/`) and open
`https://<user>.github.io/dramatic-dashboard-skill/examples/<name>/`.

## What the skill makes Claude do

- **One screen, no scroll.** The board fits a 14" laptop (1512 × 800) and a TV
  (1920 × 1080). On a phone it stacks.
- **One hero.** A ring with an orbiting dot, KPI tiles with accents, and panels chosen
  for the data: a treemap for composition, lines for change, bars for rankings,
  stages for progress, a feed for events.
- **Motion in three tiers.** An entrance that plays once, slow ambient loops (orbit,
  halo, sheen, scan, aurora), and data-driven motion (spotlight, count-up, new-row
  flash, heat pulse). The values are written down; see
  [`references/motion.md`](skills/dramatic-dashboard/references/motion.md).
- **No neon.** No text glow, no drop-shadow halos, no coloured glow shadows, no sparks.
  Highlights are frames and tints.
- **Red means act now.** It is never used as decoration.
- **Every number opens.** Each card opens a detail window you can search with words,
  `field:value`, `-exclude`, IP/CIDR or `"phrases"`. Each result opens its record. The
  card number equals the detail total, and a test checks it.
- **A calibration table** that maps feedback ("more drama", "too much", "no red",
  "not another radar") to concrete changes.
- **Verification before showing.** A static audit, screenshots at four real sizes, an
  overflow, overlap and JS-error check, and a reduced-motion pass.

## Install

### Claude Code (plugin)

```
/plugin marketplace add rhandyval/dramatic-dashboard-skill
/plugin install dramatic-dashboard@dramatic-dashboard-skill
```

### Claude Code (manual)

```bash
git clone https://github.com/rhandyval/dramatic-dashboard-skill.git
cp -r dramatic-dashboard-skill/skills/dramatic-dashboard ~/.claude/skills/dramatic-dashboard        # personal
# or: cp -r dramatic-dashboard-skill/skills/dramatic-dashboard .claude/skills/dramatic-dashboard   # per project
```

### Claude.ai / Claude Desktop

```bash
python3 tools/package_skill.py      # writes dist/dramatic-dashboard.zip
```

Upload the zip under **Settings → Capabilities → Skills**.

### Other agents (Codex CLI, Gemini CLI, …)

Copy `skills/dramatic-dashboard` into the agent's skills folder (for example
`~/.codex/skills/` or `~/.gemini/skills/`).

## Use

Just ask:

> Build a dramatic one-screen wallboard for our service desk and backups.

> This dashboard is flat and boring, add some movement, but don't overdo it.

> Too much neon. Keep it dramatic, lose the glow.

> Every card should be clickable and the details searchable.

The skill also triggers on reviews ("what's wrong with this dashboard?") and on
feedback in any language.

## What's inside

```
skills/dramatic-dashboard/
├── SKILL.md                    the contract, workflow, calibration table, red flags
├── references/
│   ├── motion.md               three tiers, tested durations/easings, forbidden list
│   ├── visual-system.md        tokens, type scale, hero/tile/panel/pill/feed components
│   ├── layout.md               12-col one-screen grid, breakpoints, drawer nav, density
│   ├── chart-choice.md         data shape → visual, what to avoid, squarified treemap
│   ├── drilldown.md            one predicate per card, detail window, search syntax
│   └── review-checklist.md     audit codes, screenshot review, click-through, honesty
├── scripts/
│   ├── drama_audit.py          static audit of HTML/CSS/JS (neon, loops, reduced motion…)
│   └── shoot.py                exact-viewport screenshots + overflow/overlap/selfTest check
└── templates/
    └── board.html              complete starter board: demo data, drill-down, search
```

```
examples/                       finished boards built with the skill (see Examples)
evals/                          prompts and fixtures for testing the skill end to end
tests/                          unit tests for the scripts, Chrome checks for the template and examples
```

The scripts use the Python 3.8+ standard library only. `shoot.py` drives the
Chrome, Edge or Chromium already installed, through the DevTools protocol.

```bash
cd skills/dramatic-dashboard
python3 scripts/drama_audit.py templates/board.html
python3 scripts/shoot.py templates/board.html --check
python3 scripts/shoot.py "templates/board.html#open=p1&q=host:web-01" --sizes 1512x800
```

Open `templates/board.html` in a browser to see the board live. It is one file
with no build step and no network requests.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

`evals/evals.json` holds prompts for checking the skill end to end, for example
with the skill-creator evaluation loop.

## License

MIT. See [LICENSE](LICENSE). The demo board uses fictional data and documentation
IP ranges (RFC 5737).
