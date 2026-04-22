import cadquery as cq
from cadquery import Vector

# Define parameters for the model
thickness = 0.15
length = 1.0
height = 0.8
hole_diameter = 0.05
hole_offset_x = 0.3
hole_offset_y = 0.25

# Create the base L-shaped block
def create_base_block():
    # Start with a rectangular box representing one leg of the L-shape
    leg1 = cq.Workplane(cq.Plane())
    leg1 = leg1.moveTo(0, 0)
    leg1 = leg1.lineTo(length, 0)
    leg1 = leg1.lineTo(length, thickness)
    leg1 = leg1.lineTo(0, thickness)
    leg1 = leg1.close()
    
    # Extrude the first leg vertically
    extruded_leg1 = leg1.extrude(height)
    
    # Create the second leg by rotating and translating
    leg2 = extruded_leg1.rotate((0, 0, 0), (1, 0, 0), -90).translate((length, 0, 0))
    
    # Combine both legs using boolean union
    combined_shape = extruded_leg1.union(leg2)
    
    return combined_shape

# Create the base block
base_block = create_base_block()

# Add the hole on one of the vertical faces
# Calculate position for the hole
hole_position = cq.Vector(hole_offset_x, 0, height/2)

# Create a circular cylinder for the hole
hole_cylinder = cq.Workplane(cq.Plane(hole_position)).circle(hole_diameter/2)

# Cut the hole through the base block
result = base_block.cut(hole_cylinder.extrude(-height))

# Final result
result = result