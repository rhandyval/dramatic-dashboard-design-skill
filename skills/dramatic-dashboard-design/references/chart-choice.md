# Choosing the visual: the data decides, not the vibe

The drama comes from composition and motion. The chart itself must be the
clearest form for the question it answers. Pick the visual for each panel from
the shape of its data:

| The question | Data shape | Use | Drama it can carry |
|---|---|---|---|
| How bad is it overall? | one headline count or ratio + a split | **hero ring** (one per board) with segments per category | orbit dot, counter-spinning halo, count-up |
| What is it made of? | share of a whole, many categories (8–40) | **squarified treemap**, top 11 + a dashed "+N more" tile | grow-in, spotlight walking the top 6 with a caption |
| Who or what is worst? | ranking | **horizontal bars**: rank · name · bar · value | bars fill on entrance and refresh |
| How is it changing? | time series, 1–3 series | **lines** with a faint area under the main series, crosshair and tooltip | line draws itself, scan band |
| How far has it got? | ordered stages (pipeline, kill chain, funnel) | **stage strip** of nodes on a line, or **lanes** (one 100 % segmented bar per stage) | light runs along the line, hot nodes pulse by heat |
| What just happened? | event stream | **live feed** with a 2 px priority accent | new rows slide in and flash once |
| Is each thing OK? | status of many items | **tile grid** or status chips with a label | changed tile flashes once |
| Is each thing OK, and since when? | status of many items over time (jobs per hour, checks per day) | **status grid**: lanes × time buckets, one cell per run, coloured by result | cells cascade in on entrance; running cells carry slow stripes (6 s) |
| Where is it concentrated? | 2 categorical dimensions | **heatmap** with a sequential scale | cells cascade in |
| Is the target met? | value vs target | **bullet bar** or a ring with a target tick | fill to value |

## Defaults to avoid

- **Radar / polar / spider charts.** They are hard to read and users tire of them
  quickly ("not everything has to be a radar"). Use one only when the user asks
  for it.
- **A rotating radar beam as decoration.** It is motion with no meaning.
- **Donuts with more than 4 slices, or several donuts.** The hero ring is the only circle.
- **Dual-axis charts.** Use two small charts, or index both series.
- **3D, gauges on every tile, speedometers.**
- **Maps when location is not the decision.** For security boards the attack matters
  more than the country it came from. Show the country as a small attribute (a flag
  in a row), not as a panel, unless the user's question is geographic.
- **Pie charts for time.** Use lines or bars.

## Order inside a panel

- Lead with what the viewer acts on: the attack before its source, the failing
  job before the healthy ones, the overdue ticket before the count.
- Sort by size or urgency, never alphabetically, unless the axis is a sequence (time, stages).
- Every chart has a sub line with its scope, for example `13 kinds · 47 open` or `per hour`.
- Empty is a state too. "Nothing open. Quiet shift." is better than a blank box.

## Squarified treemap (drop-in)

```js
// values sorted descending; returns [{x, y, w, h}] in the same order
function squarify(values, W, H) {
  var total = values.reduce(function (s, v) { return s + v; }, 0), out = [], x = 0, y = 0, w = W, h = H;
  if (!total || W <= 0 || H <= 0) return values.map(function () { return { x: 0, y: 0, w: 0, h: 0 }; });
  var sizes = values.map(function (v) { return v * W * H / total; }), row = [], i = 0;
  function worst(r, side) { var s = 0, mx = 0, mn = Infinity; r.forEach(function (v) { s += v; mx = Math.max(mx, v); mn = Math.min(mn, v); });
    return Math.max(side * side * mx / (s * s), (s * s) / (side * side * mn)); }
  function lay(r) { var s = r.reduce(function (a, b) { return a + b; }, 0);
    if (w >= h) { var cw = s / h, cy = y; r.forEach(function (v) { out.push({ x: x, y: cy, w: cw, h: v / cw }); cy += v / cw; }); x += cw; w -= cw; }
    else { var ch = s / w, cx = x; r.forEach(function (v) { out.push({ x: cx, y: y, w: v / ch, h: ch }); cx += v / ch; }); y += ch; h -= ch; } }
  while (i < sizes.length) { var side = Math.min(w, h);
    if (!row.length || worst(row.concat(sizes[i]), side) <= worst(row, side)) { row.push(sizes[i]); i += 1; } else { lay(row); row = []; } }
  if (row.length) lay(row);
  return out;
}
```

Size the tile label by area: under about 2,600 px² show the number only, and
under about 7,000 px² use a one-line name. Use a font size of
`clamp(13px, sqrt(area)/5, 34px)`.

## Lines

- Use `viewBox` with `preserveAspectRatio="none"` and `vector-effect: non-scaling-stroke`,
  so the chart stretches to its panel while the strokes stay 2 px.
- Give grid lines a 2 4 dash at `--line`, and put only two y labels in the plot (max and half).
- On hover, show a crosshair and a tooltip with every series value. A click opens that time bucket's records.
- Show at most 3 series. For more, use small multiples.
