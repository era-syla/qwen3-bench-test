import cadquery as cq
from cadquery import Vector

def generate_model():
    # Define parametric dimensions
    plate_width = 100.0
    plate_thickness = 20.0
    corner_radius = 15.0
    hole_outer_diameter = 40.0
    hole_inner_diameter = 20.0
    spiral_width = 8.0
    spiral_depth = 15.0
    spiral_start_angle = 90.0
    spiral_end_angle = 270.0
    
    # Create the base plate with rounded corners
    plate = (cq.Workplane()
        .moveTo(-plate_width/2, -plate_width/2)
        .lineTo(plate_width/2, -plate_width/2)
        .threePointArc((plate_width/2, plate_width/2), (-plate_width/2, plate_width/2))
        .lineTo(-plate_width/2, -plate_width/2)
        .extrude(plate_thickness))
    
    # Create the outer cylindrical hole
    outer_hole = (cq.Workplane()
        .moveTo(hole_outer_diameter/2, 0)
        .circle(hole_outer_diameter/2)
        .extrude(-plate_thickness))
    
    # Create the inner spiral shape using a series of connected arcs and lines
    spiral_points = []
    num_segments = 36
    for i in range(num_segments):
        angle = spiral_start_angle + (spiral_end_angle - spiral_start_angle) * (i / num_segments)
        radius = hole_inner_diameter/2 + spiral_width/2 + (hole_outer_diameter - hole_inner_diameter)/2 * (i / num_segments)
        x = radius * cq.Math.sin(cq.deg2rad(angle))
        y = radius * cq.Math.cos(cq.deg2rad(angle))
        spiral_points.append((x, y))
    
    # Connect points to form spiral
    spiral_path = cq.Workplane().add(spiral_points).close()
    
    # Extrude the spiral path to create the spiral cut
    spiral_cut = spiral_path.extrude(-spiral_depth)
    
    # Combine all elements
    result = plate.cut(outer_hole).cut(spiral_cut)
    
    return result

result = generate_model()