# Tree star

<img src="docs/images/star.png" width="49%" alt="the 46 inch three-way star on its spindle"> <img src="docs/images/connectors.png" width="49%" alt="tip, valley, top hub and center hub as printed">

A 46" star for an apple tree: three five-point outlines of 3/4" Schedule 40 PVC on one vertical axis, 60 degrees
apart, so it reads as a star from every side. 26 gray PETG connectors (12 tips, 12 valleys, a top hub and a center
hub) and 6 slip couplers that close the loops; tips, valleys and couplers take a cable tie through the pipe, the
hubs a screw. A 1-3/8" fence top rail spindle runs up the middle and drops into a post of the same rail strapped up
the trunk. Spec: `docs/specs/tree-star.md`; cut list: `out/cut_list.csv`.

```bash
uv sync
uv run pytest -n 6                       # geometry, print checks, the assembled star, plates; slow: Bambu
uv run python -m tree_star.build         # out/plates, out/step, out/cut_list.csv, out/render
```

Print the fit coupon first, then tips, valleys and couplers. Size the top rail before printing the hubs: calipers on
the plain end, or the rail gauge plate (push the rail in until it stops, measure how deep, `parts.gauge_od`).

Assembly: `docs/assembly.pdf` is a printable page of how it all connects, with the pipe sizes and cut list
(`docs/images/assembly.png`; drawn by `docs/assembly_sheet.py`).

Lights: one string per star, zip-tied 2 to an edge (mid-edge and 2" from each valley), none at the tips. The
printable sheet is `docs/lights.pdf` (`docs/images/lights.png`; drawn by `docs/lights_sheet.py`).
