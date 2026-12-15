<div align="center">

# Dramatic Dashboard Skill

### Dramatic enough for your boss's boss.<br>Honest enough that you can still look the auditor in the eye.

[![Tests](https://github.com/rhandyval/dramatic-dashboard-skill/actions/workflows/test.yml/badge.svg)](https://github.com/rhandyval/dramatic-dashboard-skill/actions/workflows/test.yml)
![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757)
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab)
![No dependencies](https://img.shields.io/badge/dependencies-none-2fe6a6)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

<img src="docs/images/store-pulse-hero.gif" width="100%" alt="Store pulse: the entrance, then a click on Outerwear, a search for parka, the product's orders, one order and back">

<sub><a href="examples/store-pulse/index.html">Store pulse</a>: the entrance, a click on Outerwear, a search for "parka", the product's orders, one order, and back. Every number on the board opens like that.</sub>

**[Gallery](#gallery)** · **[Install](#install)** · **[Use](#use)** · **[What it does](#what-the-skill-makes-claude-do)** · **[FAQ](#faq)**

</div>

<br>

> Somewhere, right now, a manager is looking at a perfectly good table and saying:
> _"Can we make it more… wow?"_
>
> The director visits on Thursday. The dashboard has to "feel alive", "look like the
> movies" and run on the big TV in the lobby. Every card must be clickable, but
> don't overdo it, and no red, because the boss doesn't like red.

This skill is for you. It makes the board look like mission control, not a casino.

## Quick start

```
/plugin marketplace add rhandyval/dramatic-dashboard-skill
/plugin install dramatic-dashboard@dramatic-dashboard-skill
```

Then tell Claude what your boss told you:

> My boss wants the ops dashboard to look dramatic for the director's visit on Thursday. Don't make it tacky.

## What usually happens

Ask an AI for a "dramatic dashboard" and you get the classic set: every number
glowing like a gaming keyboard, a radar sweep that tracks nothing (very busily),
bars that flicker every 0.4 s so it looks "real-time", red on everything because
red looks important, a page that scrolls on the 55-inch TV, and a big **47** that
nobody can explain when the director asks _"what's in the 47?"_

<table>
<tr>
<th width="50%">What "make it wow" usually gets you</th>
<th width="50%">What this skill gets you</th>
</tr>
<tr>
<td valign="top"><img src="docs/images/before-neon.gif" alt="A neon board with glowing text and a radar sweep"></td>
<td valign="top"><img src="docs/images/detail-1512x800.png" alt="The detail window behind a card, filtered to one host"></td>
</tr>
<tr>
<td valign="top"><sub>Glow, a radar, flicker, red as decoration. Impressive for about four seconds.</sub></td>
<td valign="top"><sub>Calm motion and flat accents. When the director asks "what's in the 47?", you click the 47.</sub></td>
</tr>
</table>

## The boss-to-Claude translation table

The skill ships a calibration table that turns feedback into concrete changes.
Here is the field version.

| The boss says | What it means | What the skill does |
|---|---|---|
| _"Make it more wow."_ | It looks like a spreadsheet. | One hero with a ring, an orbiting dot and numbers that count up. A spotlight walks the biggest items. |
| _"Now it's too much."_ | Something blinks more than once a second. | Fewer loops, slower loops (6 s and up), no glow at all. |
| _"Make it look like in the movies."_ | They want a radar. | A treemap, because it answers "what is this made of?" faster. The radar stays in the movies. |
| _"Why is everything red? I'm getting anxious."_ | Red is being used as decoration. | Red is kept for "act now". Gaps go grey, silent things amber. |
| _"Can I click that?"_ | They will click everything, during the meeting. | Every number opens a searchable list, and the card total equals the list total. A test checks it. |
| _"It doesn't fit the TV."_ | Someone scrolled in the lobby. | One screen, no scroll, checked at 1512 × 800, 1366 × 768 and 1920 × 1080. On a phone it stacks. |
| _"Is this real data?"_ | Is this real data? | Demo numbers carry a "Demo data" badge, and demo events arrive no faster than real ones would. |

## Gallery

Each board was built from a short brief with the skill loaded, then put through
the skill's own checks: a strict audit, screenshots at four sizes, wide fallback
fonts, and a one-minute soak in which every number must still equal its detail
total. Each is one HTML file with fictional data, no build step and no network
requests. GitHub can't run them, so these are recordings: clone the repo and open
one to click around.

<table>
<tr>
<td width="50%" valign="top">
<a href="examples/store-pulse/index.html"><img src="docs/images/examples/store-pulse.gif" alt="Store pulse"></a>
<p><b><a href="examples/store-pulse/index.html">Store pulse</a></b><br>
<sub>For the founder who refreshes the revenue figure every five minutes anyway. The ring tracks revenue against the daily target with a pace tick. A change gets colour only when it beats normal noise, so a quiet Tuesday afternoon doesn't start a panic.</sub></p>
</td>
<td width="50%" valign="top">
<a href="examples/grid-ops/index.html"><img src="docs/images/examples/grid-ops.gif" alt="Grid operations"></a>
<p><b><a href="examples/grid-ops/index.html">Grid operations</a></b><br>
<sub>An electricity control room. Red appears for exactly two feeders running over 100 %, the only things on screen that need someone to stand up. They get a flat "act now" banner with an Acknowledge button.</sub></p>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="examples/ops-wallboard/index.html"><img src="docs/images/examples/ops-wallboard.gif" alt="Ops wallboard"></a>
<p><b><a href="examples/ops-wallboard/index.html">Ops wallboard</a></b><br>
<sub>For the boss who wants security, the service desk and backups on one TV "so I can see everything". Tiles are grouped by domain, backups are a lanes × hours status grid, and all 99 numbers open their records.</sub></p>
</td>
<td width="50%" valign="top">
<a href="examples/detection-coverage/index.html"><img src="docs/images/examples/detection-coverage.gif" alt="Detection coverage"></a>
<p><b><a href="examples/detection-coverage/index.html">Detection coverage</a></b><br>
<sub>For the security lead who said "no red, it scares the directors". SIEM rules mapped to MITRE ATT&amp;CK as proven, silent or missing per tactic. Gaps are hatched grey, silent rules amber.</sub></p>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="skills/dramatic-dashboard/templates/board.html"><img src="docs/images/board.gif" alt="Incident watch, the starter board"></a>
<p><b><a href="skills/dramatic-dashboard/templates/board.html">Incident watch</a></b> · the starter template<br>
<sub>Every board begins here: hero ring, tiles, treemap with spotlight, trend, live feed, stages, rankings and the detail window with search. Copy it, swap the data, keep the drama.</sub></p>
</td>
<td width="50%" align="center">
<h3>Your board here</h3>
<p><sub>Tell Claude what your boss told you.<br>Then tell your boss it was your idea.</sub></p>
<p><a href="#quick-start"><b>Quick start →</b></a></p>
</td>
</tr>
</table>

<sub>To run the boards on the web, enable GitHub Pages (Settings → Pages → branch `main`, folder `/`) and open `https://<user>.github.io/dramatic-dashboard-skill/examples/<name>/`.</sub>

## What the skill makes Claude do

| Rule | In practice |
|---|---|
| **One screen, no scroll** | Fits a 14" laptop (1512 × 800) and a TV (1920 × 1080). On a phone it stacks. |
| **One hero** | A ring with an orbiting dot, KPI tiles with accents, and panels chosen for the data: a treemap for composition, lines for change, bars for rankings, stages for progress, a feed for events. |
| **Motion in three tiers** | An entrance that plays once, slow ambient loops (orbit, halo, sheen, scan, aurora) and data-driven motion (spotlight, count-up, new-row flash, heat pulse). Durations and easings are in [`motion.md`](skills/dramatic-dashboard/references/motion.md). |
| **No neon** | No text glow, no drop-shadow halos, no coloured glow shadows, no sparks. Highlights are frames and tints. A script fails the board if it finds glow, because taste can be automated. |
| **Red means act now** | It is never decoration. |
| **Every number opens** | A detail window you can search with words, `field:value`, `-exclude`, numbers (`total:>200`) or `"phrases"`. Each result opens its record, and the card number equals the detail total. |
| **Verified before you see it** | A static audit, screenshots at four sizes, checks for overflow, overlaps, cut-off text and JS errors, a reduced-motion pass, a soak test while the board runs live, and a pass with wide fallback fonts, because the lobby TV runs on a Linux stick that has never heard of your font. |

The rules come from many rounds of "not dramatic enough" and "now it's too much"
on a real operations dashboard.

## Install

**Claude Code, as a plugin** (recommended)

```
/plugin marketplace add rhandyval/dramatic-dashboard-skill
/plugin install dramatic-dashboard@dramatic-dashboard-skill
```

<details>
<summary><b>Claude Code, by hand</b></summary>

```bash
git clone https://github.com/rhandyval/dramatic-dashboard-skill.git
cp -r dramatic-dashboard-skill/skills/dramatic-dashboard ~/.claude/skills/dramatic-dashboard        # personal
# or: cp -r dramatic-dashboard-skill/skills/dramatic-dashboard .claude/skills/dramatic-dashboard   # per project
```

</details>

<details>
<summary><b>Claude.ai / Claude Desktop</b></summary>

```bash
python3 tools/package_skill.py      # writes dist/dramatic-dashboard.zip
```

Upload the zip under **Settings → Capabilities → Skills**.

</details>

<details>
<summary><b>Other agents (Codex CLI, Gemini CLI, …)</b></summary>

Copy `skills/dramatic-dashboard` into the agent's skills folder, for example
`~/.codex/skills/` or `~/.gemini/skills/`.

</details>

## Use

Say it the way your boss said it:

> My boss wants the ops dashboard to look dramatic for the director's visit on Thursday. Don't make it tacky.

> This dashboard is flat and boring. Add some movement, but don't overdo it.

> Too much neon. Keep it dramatic, lose the glow.

> Every card should be clickable and the details searchable.

> Dashboard-nya kurang dramatis. Tapi jangan norak, dan jangan merah.

The skill also triggers on reviews ("what's wrong with this dashboard?") and on
feedback in any language.

## FAQ

<details>
<summary><b>Will my boss like it?</b></summary>

Bosses vary. But it fits the TV, it moves, and every number has an answer. That
covers most meetings.

</details>

<details>
<summary><b>Can I still have a radar?</b></summary>

The skill will suggest a chart that answers the question faster. If you still
want the radar, it's your dashboard.

</details>

<details>
<summary><b>Does it work with my stack?</b></summary>

Plain HTML/CSS/JS, React, Vue, Svelte and server-rendered pages. The starter
board is one HTML file with no dependencies.

</details>

<details>
<summary><b>Is the motion going to make people seasick on a 75-inch screen?</b></summary>

Ambient loops run at 6 s or slower, nothing flickers, and the board respects
`prefers-reduced-motion` and pauses when the tab is hidden.

</details>

## Under the hood

<details>
<summary><b>What's inside</b></summary>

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
│   └── shoot.py                exact-viewport screenshots + overflow/overlap/selfTest/soak checks
└── templates/
    └── board.html              complete starter board: demo data, drill-down, search

examples/                       finished boards built with the skill (see Gallery)
evals/                          prompts and fixtures for testing the skill end to end
tests/                          unit tests for the scripts, Chrome checks for the template and examples
tools/package_skill.py          zips the skill for Claude.ai
tools/record_demo.py            records a board in headless Chrome into the GIFs above
```

</details>

<details>
<summary><b>Tools and tests</b></summary>

The scripts use the Python 3.8+ standard library only. `shoot.py` drives the
Chrome, Edge or Chromium already installed, through the DevTools protocol.
`record_demo.py` also needs `gifski` or `ffmpeg`; the cursor in the recordings is
drawn for the recording.

```bash
cd skills/dramatic-dashboard
python3 scripts/drama_audit.py templates/board.html
python3 scripts/shoot.py templates/board.html --check
python3 scripts/shoot.py "templates/board.html#open=p1&q=host:web-01" --sizes 1512x800
```

Run the tests from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

`evals/evals.json` holds prompts for checking the skill end to end, for example
with the skill-creator evaluation loop.

</details>

---

<div align="center">
<sub>MIT licensed. See <a href="LICENSE">LICENSE</a>. All boards use fictional companies, fictional data and documentation IP ranges (RFC 5737).<br>Any resemblance to your boss is coincidental.</sub>
</div>
