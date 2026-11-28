# solidcraft#23764: the corner cell

The figure for [tangency-labs/solidcraft#23764](https://github.com/tangency-labs/solidcraft/issues/23764)
("SSI: the field path drops a touch point at a patch's corner"): route 1's rounded zero set cutting
off the corner, and route 2's valley stretch along the edge s = 1, against the exact field.

![The corner cell of both routes](corner-cell.svg)

- `corner-cell.svg`: the figure, live text (`outlineText: false`), as embedded in the issue.
- `corner-cell.vectorcraft`: its editable source.
- `corner-cell.png`: VectorCraft's own render at 1.5×, checked before the SVG was exported.
- `commands.json`: every drawing step, as run. `gen.py` writes it (`python3 -I gen.py > commands.json`).

## Where the numbers come from

PROBE_TRACE runs of a probe that was not merged (`crates/ssi/tests/corner_touch_probe.rs`, with
`eprintln!` lines in `trace2d.rs`), on the solidcore mirror at `432006634`, whose `crates/ssi` is
identical to solidcraft `f20142d5ff`. Both runs traced the whole patch as one cell, `[0,1]×[0,1]`.
- **Route 1** (corner (0, 0), 38 mm rise):
  - the valley covered t ∈ [0.04534, 1], and the gap [0, 0.04534] was swept;
  - one arc came out, over t ∈ [0, 4.052e-8], from (3.889988e-6, 0) to (0, 3.889987e-6) mm;
  - the corner value was −3.734e-16.
- **Route 2** (corner (1, 1), 19 mm rise):
  - the valley covered t ∈ [0, 0.03624], and the gap [0.03624, 1] was swept;
  - no arc came out;
  - the corner value was +1.656e-17, and the smallest coefficient of g on the edge s = 1 was 1.04e-17.
- **`link`** = 1e-7 × 155.8 mm = 1.558e-5 mm, as given in the issue.

The squares are to scale in (s, t). The exact level sets are those of X² + Y² + X²Y²/4096, with X
and Y the distances in mm from the touch along the patch's edges. The inset is the corner magnified
4.1 million times. Where the middle of the arc's 3 points lies was not recorded, so it is drawn at 45°.

## How it was made

Drawn with the official VectorCraft 0.24.1 Linux release (`vectorcraft-cli` sha256
`de5a334c0519b7f90fa65965b98a8c2c444bbe4460b937e1902beb84dd47259d`), headless:

```
VECTORCRAFT_NO_PREFS=1 XDG_CONFIG_HOME=<dir> XDG_CACHE_HOME=<dir> RAYON_NUM_THREADS=2 \
  nice -n 10 vectorcraft-cli --safe-mode run --commands commands.json
vectorcraft-cli --safe-mode run --in corner-cell.vectorcraft --cmd document.export \
  --params '{"path": "corner-cell.svg", "format": "svg", "artboard": 0, "svg": {"outlineText": false, "decimals": 7, "metadata": true}}'
```

Style: solidcore's `docs/agent-style.md` "Figures". Helvetica is not installed on the machine that
drew it, so VectorCraft rendered the PNG in Source Sans 3. The source and the SVG keep Helvetica,
and a headless Chrome render of the SVG, in Nimbus Sans (Helvetica's metrics), was checked for
overlaps.
