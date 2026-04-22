import cadquery as cq
from cadquery import Vector

def generate_model():
    # Define parametric dimensions
    base_width = 20.0
    base_height = 15.0
    arch_height = 80.0
    arch_radius = 40.0
    wall_thickness = 3.0
    hole_diameter = 6.0
    
    # Create the base plate on left side
    base_left = (cq.Workplane(cq.Plane(cq.Vector(-base_width/2, 0, 0)))
        .moveTo(0, 0)
        .lineTo(base_width, 0)
        .lineTo(base_width, -base_height)
        .lineTo(0, -base_height)
        .close()
        .extrude(base_height))
    
    # Create the base plate on right side
    base_right = (cq.Workplane(cq.Plane(cq.Vector(base_width/2, 0, 0)))
        .moveTo(0, 0)
        .lineTo(base_width, 0)
        .lineTo(base_width, -base_height)
        .lineTo(0, -base_height)
        .close()
        .extrude(base_height))
    
    # Add mounting hole to right base
    base_right = base_right.cut(cq.Workplane(cq.Plane(cq.Vector(base_width/2, 0, 0)))
        .circle(hole_diameter/2))
    
    # Create the arch structure
    arch_profile = (cq.Workplane(cq.Plane(cq.Vector(0, 0, 0)))
        .moveTo(-arch_radius + wall_thickness/2, 0)
        .arc(-wall_thickness/2, arch_radius, 0, 90, True)
        .lineTo(-wall_thickness/2, arch_radius)
        .lineTo(wall_thickness/2, arch_radius)
        .arc(wall_thickness/2, arch_radius, 0, 90, True)
        .lineTo(wall_thickness/2, 0)
        .close())
    
    arch_sweep = arch_profile.sweep(cq.Workplane(cq.Plane(cq.Vector(0, 0, 0)))
        .lineTo(arch_height, 0)
        .lineTo(arch_height, arch_height)
        .lineTo(0, arch_height)
        .lineTo(0, 0)
        .close(), False, False)
    
    # Combine all parts
    result = base_left.union(base_right).union(arch_sweep)
    
    return result

result = generate_model()