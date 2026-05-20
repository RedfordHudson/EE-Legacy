import bpy

# Function to update Geometry Node input
def update_geometry_nodes(data):
    obj = bpy.context.active_object
    if obj and obj.modifiers:
        modifier = obj.modifiers.get("GeometryNodes")
        if modifier and modifier.node_group:
            # Update a node input (e.g., a float value)
            modifier["Input_1"] = float(data)