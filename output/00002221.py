import cadquery as cq
from cadquery import Vector

def generate_model():
    # Define parametric dimensions
    flange_width = 10.0
    web_height = 5.0
    thickness = 2.0
    length = 100.0
    
    # Create the L-shaped profile in the XY plane
    profile = (cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(flange_width, 0)
        .lineTo(flange_width, -thickness)
        .lineTo(thickness, -thickness)
        .lineTo(thickness, 0)
        .close())
    
    # Extrude the profile along the Z-axis to create the 3D object
    result = profile.extrude(length)
    
    return result

result = generate_model()