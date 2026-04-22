import cadquery as cq
from cadquery import Vector

def generate_model():
    # Define parametric dimensions
    thickness = 20.0
    frame_width = 150.0
    frame_height = 100.0
    leg_length = 40.0
    leg_width = 30.0
    
    # Create the main rectangular frame by extruding a profile
    profile = (cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(frame_width, 0)
        .lineTo(frame_width, frame_height)
        .lineTo(0, frame_height)
        .close())
    
    frame = profile.extrude(thickness)
    
    # Create the mounting legs at both ends of the frame
    leg_profile = (cq.Workplane("XZ")
        .moveTo(-leg_width/2, 0)
        .lineTo(leg_width/2, 0)
        .lineTo(leg_width/2, leg_length)
        .lineTo(-leg_width/2, leg_length)
        .close())
    
    leg_left = leg_profile.extrude(thickness).translate((0, 0, -frame_height/2))
    leg_right = leg_profile.extrude(thickness).translate((frame_width, 0, -frame_height/2))
    
    # Combine all parts into one solid
    result = frame.union(leg_left).union(leg_right)
    
    return result

result = generate_model()