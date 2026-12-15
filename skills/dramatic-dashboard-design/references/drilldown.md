# Drill-down: every number opens, every result opens

A number you cannot open feels broken. The contract:

1. **Every hero, tile, panel, chart element and row is clickable.**
2. **It opens a detail window** that lists the records behind the number.
3. **The detail is searchable.**
4. **Every result opens its record.** The record links to its neighbours (same host,
   same type, same source) and, where one exists, to the source system.
5. **The number on the card equals the total in the detail.** Test this.

## One predicate, two uses

The card count and the detail list must come from the same function. If they
are computed separately, they drift apart.

```js
var VIEWS = {
  open:     { title: 'Open incidents', test: function (x) { return inRange(x) && x.status !== 'resolved'; } },
  breached: { title: 'Past SLA',       test: function (x) { return inRange(x) && x.status !== 'resolved' && now > x.due; } }
};
card.textContent = data.filter(VIEWS.breached.test).length;      // the card
Detail.open({ kind: 'list', title: VIEWS.breached.title, test: VIEWS.breached.test });   // the detail
```

With a server API, send the view key (`/api/board/list?view=breached&range=24h`)
and let the server reuse the predicate that computed the board numbers. Write
one test per card that compares the card number with the detail total, and run
it against production-shaped data.

**Register every number as you render it.** This covers the hero, tiles,
treemap tiles, stage counts and ranking values: anything a viewer can read and
click. Keep `{ element, spec }` pairs, and have `window.Board.selfTest()` compare
each element's `data-count` with the size of its spec's list. The starter's
`reg()` does this for counts. For a sum, average or ratio, register a
`measure(list)` function with the element and compare its result, formatted the
way the card formats it, with what the card shows. `shoot.py --check` runs the test, and `--soak 60` repeats it
every 2 s, which catches numbers that go stale between polls.

- **A data push re-renders every number, or none.** If a live event updates the
  hero and the feed but not the rankings, the board disagrees with itself until
  the next poll. Re-render the whole board without replaying the entrance.
- **A percentage** is checked through its parts: the numerator list and the
  denominator list each open, and the shown % equals `num / den` with the same
  rounding.
- **An average** (restoration time, basket size) opens the records it averages;
  the count line shows "52 restored · avg 1h 32m" and the test recomputes the
  average from the detail list with the same rounding.
- **A sum** (alerts, MW, revenue) opens the records it adds up. The detail's
  count line shows both figures ("12 rules · 3,481 alerts"), and the test sums
  the same field over the detail list.
- **Scopes must match.** If the card counts "open now" and the detail lists
  "opened in 24 h", the numbers will differ, and both of them are right. Give
  them one scope.

## Spec kinds

| kind | Opened from | Shows | A row opens |
|---|---|---|---|
| `list` | hero, tile, feed panel, trend bucket, ranking row, treemap tile | the records matching `test` | `record` |
| `groups` | panel background or Details on a treemap, ranking or stage panel | the full ranking (all groups, not only the top 8 shown) | `list` for that group |
| `record` | a list row or a feed row | every field, plus related links | `list` (same host, same type…) |

## The detail window

- It is a modal on desktop and full-screen on phones. It opens with a 220 ms pop and has a dark scrim.
- **Breadcrumbs** form a stack (`Attack map › SSH brute force › INC-42601`) and each crumb goes back to its level.
- **Header:** title, kicker (scope and range), close button (×, title "Close (Esc)").
- **Search** is focused on open and debounced at 200–280 ms. Next to it is a live count: `13 of 47 incidents`.
- **Search syntax** (show it as a one-line hint under the box):
  - `words` match at the start of a word (`plan` finds "planned"; `-planned`
    does not drop "unplanned") and `"exact phrase"` matches the phrase;
  - `-word` excludes;
  - `field:value` filters a field, also from the start of a word, so
    `region:co` finds Colorado and not New Mexico. Examples: `host:db-core`,
    `p:1`, `status:new`;
  - numeric fields compare: `total:>200`, `load:>=90`, `cust:<50`;
  - an IP or CIDR (`203.0.113.0/24`) matches source and target addresses, when
    the domain has addresses. Leave it out where none exist; do not invent them.
- Matched words are highlighted with a tinted `<mark>`.
- **Pagination:** 50–60 rows, then "Show N more". Never render 10,000 rows.
- **Empty search:** say what was searched and suggest removing a filter.
- **Keyboard:**
  - Esc clears a non-empty search first, then goes back one level, then closes.
    The search box has focus on open, so a rule that only goes back "when the
    search box is not focused" closes the whole stack by surprise;
  - Tab stays inside the window;
  - closing returns focus to the card that opened it;
  - rows are `role="button" tabindex="0"` and open with Enter or Space.
- **Motion:** while the window is open, the board keeps running but the spotlight
  pauses. When the window closes, the spotlight resumes.

## Several record types

Real boards mix kinds: outages, events, feeders, crews, readings. Give each
kind one descriptor and let every spec name its kind:

```js
var KINDS = {
  outage: { noun: 'outages', row: outageRow, fields: ['id', 'feeder', 'cust', 'cause', 'stage'], help: 'feeder:BRS-F02  cust:>500  -planned', related: outageLinks },
  feeder: { noun: 'feeders', row: feederRow, fields: ['id', 'sub', 'load'], help: 'load:>=90  sub:VBH', related: feederLinks }
};
Detail.open({ kind: 'list', of: 'outage', title: 'Major outages', test: VIEWS.major.test });
```

The list uses the kind's row renderer, search help and count noun; the record
view prints the kind's fields; related links may cross kinds (an outage opens
its feeder, a feeder opens its outages). Numeric fields take `>`, `>=`, `<`.

## Rebuilt rows keep focus

Lists are rebuilt on every refresh. Give each row a `data-key` (the record id or
group key). Before rebuilding, remember the key of the focused row, then focus
the new row with that key afterwards. Otherwise a keyboard user is thrown back
to the top of the page every 30 s.

## Clickable cards without nested-click bugs

A panel is clickable and so are the items inside it. Only the innermost
clickable element should act:

```js
panel.addEventListener('click', function (e) {
  if (e.target.closest('.is-click, button, [role=button], a')) return;   // an inner item handles it
  openGroups();
});
```

Do not nest `role="button"` inside `role="button"`. The panel itself is not a
button: it handles clicks on its background and carries a real `DETAILS ›`
button for the keyboard. Its rows are the buttons.

A tile with secondary links ("34 active · **2 major** · **7 planned**") is a
plain container holding one main button (the big number and label) and small
link buttons beside it, never one button wrapped around the others.

For the affordance, show `cursor: pointer`, a `DETAILS ›` pill in the panel
head, a chevron that fades in on hover and a border that brightens. There is no
glow.

## Deep links

Support `#open=<view>&q=<search>`, so a board can be linked to "P1 open, host db-core".
The same link opens the right window for screenshots, demos and incident
hand-offs.
