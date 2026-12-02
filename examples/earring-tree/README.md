# Earring tree

<img src="docs/images/front.png" width="35%" alt="A red Christmas-tree tab, three tiers on a trunk, with two small holes side by side in the bottom tier"> <img src="docs/images/iso.png" width="55%" alt="The tree lying flat as printed, chamfered all round, the holes countersunk">

A little red Christmas tree, 30 × 50 mm (about 1.2" × 2") and 3 mm thick, that holds one pair of earrings: two
1.6 mm holes side by side in the bottom tier, 12 mm apart, for studs or hooks. A 0.8 mm 45-degree chamfer runs
round the top edge and opens into each hole as a countersink. Red PLA (AMS slot 1), one piece, flat, no supports.

Sizes in `earring_tree/params.py`; design in `docs/specs/earring-tree.md`.

```bash
uv sync
uv run pytest -n 6                      # printable, size, chamfer, holes, the plate file, a Bambu Studio slice (~70 s)
uv run python -m earring_tree.build     # out/plates/earring_tree_1.3mf (opens red PLA), out/step, out/render
```
