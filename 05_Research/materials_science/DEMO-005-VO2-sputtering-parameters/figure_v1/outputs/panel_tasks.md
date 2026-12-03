Produce panel **a** of Figure 1. You are one of 2 parallel panel-makers; the composer tiles results on a 12-column grid.

## Figure narrative (the one sentence this whole figure makes true)
> Under the paper's six current-study substrate-temperature settings, the reported phase is V2O5 at 350–450 °C and VO2 at 500–600 °C; the 650 °C table row is separately cited.

Neighbours: b=primary:categorical observations by numeric setting

## Your panel
- **role:** schematic · **chart family:** process-condition summary
- **message:** Show the fixed reported deposition conditions before the phase outcome.
- **what to show:** Summarize Ar/O2 flow, DC power, both pressure forms, duration, target purity, and substrates without implying these are universal settings.
**Data:** `../parameters.yaml` — transcribed Methods and Table 1 values


## §2 Label discipline — ceiling AND floor
- **Floor (§2.1, non-negotiable):** every distinct mark, series, glyph, comparator
  is IDENTIFIABLE from this panel alone. Identity labels (what it is) do NOT count
  against the budget and are never removed. Comparator labels must be self-
  explanatory ("prior method", "ablation" — never "previous"/"old"/"v1").
- **Ceiling:** ≤0 *narrative* annotations (callouts, value labels, brackets,
  arrows) beyond title/axis/tick labels and identity labels.
- n=, held-fixed, footnotes, code expansions, exclusion rationale → CAPTION.
- Title is a standalone-parseable takeaway (read-aloud-cold test). Small-multiple
  rows: ONE row-header; per-subplot identity = x-axis label.
- One direction arrow per ROW (leftmost margin).

## §3.5 Fill the box
- Box is **1777×496 px (aspect 3.58)**. Data envelope must occupy ≥75% of it.
  Set `fig.subplots_adjust(...)` so the axes fill the box minus labels; do not centre
  a small plot in a large canvas.

## Hard rendering constraints
- Environment `figures`, Python/matplotlib. Load `figure-style`, call `apply_figure_style()`,
  then **immediately** `import matplotlib as mpl; mpl.rcParams['savefig.bbox']=None` (the style helper
  sets it to `'tight'`, which silently resizes the canvas).
- `fig = plt.figure(figsize=(5.923,1.653), dpi=300)`; `fig.savefig('panel_a.png', dpi=300, transparent=True)`. **No `bbox_inches='tight'`, no `plt.tight_layout()`, no `constrained_layout`** — they change pixel dimensions. Use `fig.subplots_adjust(...)` only.
- Reserve top-left ~10×6 mm clear for the composer's panel letter. Do NOT draw your own.
- **§9 Render-then-verify:** after savefig, (a) `from PIL import Image; assert
  Image.open('panel_a.png').size==(1777,496)` — if not, you used tight_layout/
  constrained_layout/bbox-tight somewhere, undo it; (b) collect every visible `Text`
  window_extent and assert none overlaps another, crosses a spine, or exceeds the canvas.
  Fix and re-save until both pass — do not ship a panel that fails either check.
- Design rules (load `figure-style`) apply in full.

Save the panel as `panel_a.png`; report `figure_filename` and `labels_used`.

---

Produce panel **b** of Figure 1. You are one of 2 parallel panel-makers; the composer tiles results on a 12-column grid.

## Figure narrative (the one sentence this whole figure makes true)
> Under the paper's six current-study substrate-temperature settings, the reported phase is V2O5 at 350–450 °C and VO2 at 500–600 °C; the 650 °C table row is separately cited.

Neighbours: a=schematic:process-condition summary

## Your panel
- **role:** primary · **chart family:** categorical observations by numeric setting
- **message:** Display the six current-study temperature-to-phase labels and the cited 650 °C comparator separately.
- **what to show:** Plot each reported substrate-temperature setting as a discrete observation; do not interpolate a phase boundary. Distinguish current-study rows from the open 650 °C cited comparator.
**Data:** `phase_data.csv` — Table 1 phase rows; 650 °C is reference-marked [17]


## §2 Label discipline — ceiling AND floor
- **Floor (§2.1, non-negotiable):** every distinct mark, series, glyph, comparator
  is IDENTIFIABLE from this panel alone. Identity labels (what it is) do NOT count
  against the budget and are never removed. Comparator labels must be self-
  explanatory ("prior method", "ablation" — never "previous"/"old"/"v1").
- **Ceiling:** ≤1 *narrative* annotations (callouts, value labels, brackets,
  arrows) beyond title/axis/tick labels and identity labels.
- n=, held-fixed, footnotes, code expansions, exclusion rationale → CAPTION.
- Title is a standalone-parseable takeaway (read-aloud-cold test). Small-multiple
  rows: ONE row-header; per-subplot identity = x-axis label.
- One direction arrow per ROW (leftmost margin).

## §3.5 Fill the box
- Box is **1777×767 px (aspect 2.32)**. Data envelope must occupy ≥75% of it.
  Set `fig.subplots_adjust(...)` so the axes fill the box minus labels; do not centre
  a small plot in a large canvas.

## Hard rendering constraints
- Environment `figures`, Python/matplotlib. Load `figure-style`, call `apply_figure_style()`,
  then **immediately** `import matplotlib as mpl; mpl.rcParams['savefig.bbox']=None` (the style helper
  sets it to `'tight'`, which silently resizes the canvas).
- `fig = plt.figure(figsize=(5.923,2.557), dpi=300)`; `fig.savefig('panel_b.png', dpi=300, transparent=True)`. **No `bbox_inches='tight'`, no `plt.tight_layout()`, no `constrained_layout`** — they change pixel dimensions. Use `fig.subplots_adjust(...)` only.
- Reserve top-left ~10×6 mm clear for the composer's panel letter. Do NOT draw your own.
- **§9 Render-then-verify:** after savefig, (a) `from PIL import Image; assert
  Image.open('panel_b.png').size==(1777,767)` — if not, you used tight_layout/
  constrained_layout/bbox-tight somewhere, undo it; (b) collect every visible `Text`
  window_extent and assert none overlaps another, crosses a spine, or exceeds the canvas.
  Fix and re-save until both pass — do not ship a panel that fails either check.
- Design rules (load `figure-style`) apply in full.

Save the panel as `panel_b.png`; report `figure_filename` and `labels_used`.