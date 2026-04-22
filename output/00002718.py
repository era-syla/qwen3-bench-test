import cadquery as cq
from cadquery import Vector

def create_model():
    # Define parameters for the U-channel profile
    width = 100.0       # Overall width of the base
    height = 200.0      # Height of the vertical walls
    thickness = 20.0    # Thickness of all walls
    
    # Create the solid body by extruding a 2D profile
    # The profile is a U-shape with rounded corners at the top
    profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(width, 0)
        .lineTo(width, thickness)
        .threePointArc((width - thickness/2, thickness + thickness/2), (width, thickness + thickness))
        .lineTo(thickness, thickness + thickness)
        .threePointArc((thickness/2, thickness + thickness/2), (0, thickness + thickness))
        .lineTo(0, 0)
    )
    
    # Extrude the profile to create the 3D model
    result = profile.extrude(height)
    
    return result

result = create_model()