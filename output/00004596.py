import cadquery as cq
from cadquery import Vector

# Define parametric dimensions
outer_diameter = 100.0
inner_diameter = 40.0
total_length = 200.0
section_length_1 = 75.0
section_length_2 = total_length - section_length_1

# Create the first cylindrical section with a hole
cylinder1 = (
    cq.Workplane()
    .circle(outer_diameter / 2)
    .extrude(section_length_1)
    .cutThruAll(cq.Workplane().circle(inner_diameter / 2))
)

# Create the second cylindrical section with a hole
cylinder2 = (
    cq.Workplane()
    .circle(outer_diameter / 2)
    .extrude(section_length_2)
    .cutThruAll(cq.Workplane().circle(inner_diameter / 2))
)

# Combine both sections along the X-axis
result = cylinder1.moved(cq.Vector(section_length_1, 0, 0)).union(cylinder2)