"""Rebuild both models with Python 3.12 and CadQuery 2.6.1.

Use the package drawings on page 1 of the two Kingbright datasheets.
https://www.kingbrightusa.com/images/catalog/SPEC/APTR3216F3C.pdf
https://www.kingbrightusa.com/images/catalog/SPEC/APTR3216P3BT.pdf

Units are mm. Pin 1 is at negative X. The terminal seating plane is Z=0.
The moulding points into the board. The finish, plating thickness, die,
edge radii and printed marking are illustrative. Solder is omitted.
"""
from pathlib import Path

import cadquery as cq


def box(x, y, z, bottom):
    return cq.Workplane("XY", origin=(0, 0, bottom)).box(
        x, y, z, centered=(True, True, False)
    )


def package(part):
    assembly = cq.Assembly(name=part)
    # A thin wrap at each end joins the two faces of each terminal.
    terminal = box(0.02, 1.6, 0.25, 0).translate((1.59, 0, 0))
    foot = box(0.48, 1.6, 0.02, 0).translate((1.34, 0, 0))
    cap = box(0.48, 1.44, 0.02, 0.23).translate((1.34, 0, 0))
    terminal = terminal.union(foot).union(cap)
    metal = cq.Color(0.78, 0.79, 0.80)
    assembly.add(terminal.mirror("YZ"), name="Pin1", color=metal)
    assembly.add(terminal, name="Pin2", color=metal)

    # Recess the green T into the exposed face to preserve the 0.25 height.
    mark = box(0.50, 1.6, 0.01, 0.24).translate((0.37, 0, 0))
    mark = mark.union(box(1.0, 0.30, 0.01, 0.24).translate((-0.38, 0, 0)))
    carrier = box(3.16, 1.6, 0.25, 0).cut(mark)
    carrier = carrier.cut(terminal).cut(terminal.mirror("YZ"))
    assembly.add(carrier, name="Carrier", color=cq.Color(0.94, 0.92, 0.82))
    assembly.add(mark, name="Mark", color=cq.Color(0.04, 0.38, 0.23))

    lens = box(1.40, 1.60, 0.80, -0.80).edges("<Z").fillet(0.035)
    if part == "APTR3216F3C":
        die = box(0.30, 0.30, 0.10, -0.10)
        assembly.add(die, name="Die", color=cq.Color(0.30, 0.24, 0.32))
        assembly.add(lens.cut(die), name="WaterClear", color=cq.Color(0.78, 0.9, 0.96, 0.4))
    else:
        assembly.add(lens, name="BlackDiffused", color=cq.Color(0.07, 0.07, 0.11))
    return assembly


if __name__ == "__main__":
    for number in ("APTR3216F3C", "APTR3216P3BT"):
        path = Path(__file__).with_name(number + ".step")
        package(number).export(str(path))
        # Open CASCADE pads some records with spaces at line endings.
        lines = path.read_text().splitlines()
        path.write_text("".join(line.rstrip() + "\n" for line in lines))
        model = cq.importers.importStep(str(path)).val()
        bounds = model.BoundingBox()
        assert model.isValid()
        assert all(abs(a - b) < 1e-6 for a, b in zip(
            (bounds.xlen, bounds.ylen, bounds.zmin, bounds.zmax),
            (3.2, 1.6, -0.8, 0.25),
        ))
        print(f"Verified {path.name}")
