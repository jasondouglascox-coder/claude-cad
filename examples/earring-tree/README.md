# Earring tree

<img src="docs/images/both.png" width="70%" alt="The red tree tab with two earring holes, and beside it the red tree-shaped lid with nine green bauble domes">

<img src="docs/images/front.png" width="25%" alt="The tab from the front: three tiers on a trunk, two small holes in the bottom tier"> <img src="docs/images/lid.png" width="45%" alt="The lid: a chamfered tree-shaped shell with green baubles on top">

A little red Christmas tree, 24 × 40 mm and 2.4 mm thick, that holds one pair of stud earrings: two 1.6 mm holes
side by side in the bottom tier, 9.6 mm apart. A 0.6 mm 45-degree chamfer runs round the top edge and opens into
each hole as a countersink. Red PLA (AMS slot 1), one piece, flat, no supports.

The lid is a tree-shaped shell that slides down over the tab (0.15 mm gap each side) and sits on the table round
it, with 5 mm of room above the tab for the stud fronts. It is 8.6 mm tall, red with nine green bauble domes on top
(green PLA in slot 2, one color swap), and prints right side up: its roof bridges the inside (15 mm at the widest),
out of sight.

Sizes in `earring_tree/params.py`; design in `docs/specs/earring-tree.md`.

```bash
uv sync
uv run pytest -n 6                      # tab and lid: printable, sizes, fit, the plate files, Bambu slices (~60 s)
uv run python -m earring_tree.build     # out/plates/earring_tree_1.3mf (red), tree_lid_1.3mf (red + green), out/step, out/render
```
