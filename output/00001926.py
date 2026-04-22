import cadquery as cq
from cadquery import Vector

def generate_model():
    # Define parametric dimensions
    main_diameter = 100.0
    main_length = 150.0
    shaft_diameter = 30.0
    shaft_height = 80.0
    collar_diameter = 40.0
    collar_width = 20.0
    
    # Create the main cylindrical body
    body = (cq.Workplane()
        .circle(main_diameter / 2)
        .extrude(main_length))
    
    # Create the shaft with a collar
    shaft_base = (cq.Workplane()
        .circle(shaft_diameter / 2)
        .extrude(shaft_height))
    
    # Add the collar to the shaft
    shaft_with_collar = (cq.Workplane()
        .circle(collar_diameter / 2)
        .extrude(-collar_width))
    
    # Combine all parts
    result = body.union(shaft_base).union(shaft_with_collar)
    
    return result

result = generate_model()