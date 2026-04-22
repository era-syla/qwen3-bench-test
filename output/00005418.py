import cadquery as cq
from cadquery import Vector

# Define parameters for the model
L = 100.0  # Length of the main body
W = 50.0   # Width of the main body
H = 20.0   # Height of the vertical face
t = 5.0    # Thickness of the top plate

# Create the base rectangular prism (main body)
base = cq.Workplane().box(L, W, H)

# Create the triangular wedge on top
# First, create a 2D profile in the XY plane at Z=H
profile = cq.Workplane().moveTo(0, 0).lineTo(L, 0).lineTo(L/2, W).close()

# Extrude this profile to form the wedge, with thickness t
wedge = profile.extrude(cq.Vector(0, 0, -t))

# Combine the base and the wedge
result = base.union(wedge)