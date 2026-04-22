import cadquery as cq
from cadquery import Vector

def generate_model():
    # Define parameters for the model dimensions
    thickness = 10.0
    base_width = 50.0
    base_length = 80.0
    arm_length = 200.0
    arm_height = 60.0
    
    # Start with a workplane at the origin
    wp = cq.Workplane(cq.Plane())
    
    # Create the base rectangle
    base_rect = (wp
        .moveTo(0, 0)
        .lineTo(base_width, 0)
        .lineTo(base_width, base_length)
        .lineTo(0, base_length)
        .close()
    )
    
    # Extrude the base to create the bottom part
    base_part = base_rect.extrude(thickness)
    
    # Create the arm by moving to one end of the base and extruding upwards
    arm_start_point = cq.Vector(0, base_length, 0)
    arm_wp = base_part.faces().filter(lambda f: f.normalAt().dot(cq.Vector(0, 0, 1)) > 0).val()[0].workplane(loc=arm_start_point)
    
    arm_rect = (arm_wp
        .moveTo(0, 0)
        .lineTo(base_width, 0)
        .lineTo(base_width, arm_height)
        .lineTo(0, arm_height)
        .close()
    )
    
    # Extrude the arm in the negative X direction
    arm_part = arm_rect.extrude(-arm_length)
    
    # Combine the base and arm parts
    final_part = base_part.union(arm_part)
    
    # Round all edges with a radius of 2mm
    rounded_part = final_part.edges().round(2)
    
    return rounded_part

result = generate_model()