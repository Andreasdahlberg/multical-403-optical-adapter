"""Rebuild the nominal Standex 4003004026 magnet with CadQuery 2.6.1.

Dimensions in mm from https://www.farnell.com/datasheets/91199.pdf
The footprint sets the insertion depth. No pole orientation is implied.
"""
from pathlib import Path

import cadquery as cq


if __name__ == "__main__":
    magnet = cq.Workplane("XY").circle(2.5).extrude(4.0)
    model = cq.Assembly(name="SMCO5_5x4mm")
    model.add(magnet, name="SmCo5", color=cq.Color(0.48, 0.49, 0.51))
    path = Path(__file__).with_name("SMCO5_5x4mm.step")
    model.export(str(path))
    lines = path.read_text().splitlines()
    path.write_text("".join(line.rstrip() + "\n" for line in lines))
    part = cq.importers.importStep(str(path)).val()
    assert part.isValid()
    bounds = part.BoundingBox()
    assert abs(bounds.xlen - 5) < 1e-6 and abs(bounds.zlen - 4) < 1e-6
