import bpy

def reset_canvas():
    """
    Delete all objects in the current Blender scene to reset the canvas.
    """

    try:
        bpy.ops.object.mode_set(mode='OBJECT')
    except:
        pass

    # Select all objects in the scene
    bpy.ops.object.select_all(action='SELECT')
    
    # Delete all selected objects
    bpy.ops.object.delete()

    # Optionally, clear unused data (meshes, materials, etc.)
    bpy.ops.outliner.orphans_purge(do_recursive=True)

def delete_object_and_children(object_name):
    """
    Deletes an object and all its children in Blender.
    
    Args:
        object_name (str): Name of the object to delete.
    """
    # Get the object by name
    obj = bpy.data.objects.get(object_name)
    
    if obj is None:
        print(f"Object '{object_name}' not found.")
        return
    
    # Recursively find all children of the object
    def get_all_children(obj):
        children = []
        for child in obj.children:
            children.append(child)
            children.extend(get_all_children(child))  # Recursively add grandchildren
        return children
    
    # Get all children of the object
    children = get_all_children(obj)
    
    # Delete the children
    for child in children:
        # print(f"Deleting child: {child.name}")
        bpy.data.objects.remove(child, do_unlink=True)
    
    # Delete the parent object
    # print(f"Deleting object: {object_name}")
    bpy.data.objects.remove(obj, do_unlink=True)

def get_obj(object_name):
    return bpy.data.objects.get(object_name)

def link_camera(target_name):
    camera = get_obj('Camera')
    camera.constraints["Track To"].target = get_obj(target_name)

def performance_mode():
    space_data = bpy.context.space_data
    overlay = space_data.overlay
    overlay.show_axis_x = False
    overlay.show_axis_y = False
    overlay.show_cursor = False
    overlay.show_annotation = False
    overlay.show_cursor = False
    overlay.show_object_origins = False
    overlay.show_outline_selected = False


    space_data.shading.type = 'MATERIAL'



def deleteAll():
    
#    objects = bpy.context.scene.objects[2:]
#    
#    for o in objects:
#        o.delete(use_global=False)

#    breaks when in edit mode

    bpy.ops.object.select_all(action='SELECT')
    
#    delete animation data
    
    for o in bpy.context.selected_objects:
        o.animation_data_clear()

    bpy.ops.object.delete() 

def change_object_color(obj, color):
    """
    Changes the color of an object in Blender.
    
    Args:
        object_name (str): Name of the object to change the color of.
        color (tuple): RGBA color as a tuple (e.g., (1.0, 0.0, 0.0, 1.0) for red).
    """
    # Get the object by name
    # obj = bpy.data.objects.get(object_name)
    
    # if obj is None:
    #     print(f"Object '{object_name}' not found.")
    #     return
    
    # Ensure the object has a material
    if not obj.data.materials:
        # Create a new material if none exists
        mat = bpy.data.materials.new(name=f"{obj.name}_Material")
        obj.data.materials.append(mat)
    else:
        # Use the first material slot
        mat = obj.data.materials[0]
    
    # Enable 'Use Nodes' for the material
    mat.use_nodes = True
    
    # Get the material's node tree
    nodes = mat.node_tree.nodes
    
    # Find or create the Principled BSDF node
    bsdf_node = nodes.get("Principled BSDF")
    if bsdf_node is None:
        bsdf_node = nodes.new(type="ShaderNodeBsdfPrincipled")
        nodes["Material Output"].inputs[0].connect(bsdf_node.outputs[0])
    
    # Set the color
    bsdf_node.inputs["Base Color"].default_value = color
    # print(f"Changed color of '{object_name}' to {color}")

# == [ OLD ] ==

def applyMaterial(o,rgba=(1,1,1,1),opacity=1):

    # Create a new material
    mat = bpy.data.materials.new("")
    mat.use_nodes = True
    
    node_inlets = mat.node_tree.nodes["Principled BSDF"].inputs
    
#    apply color
#    mat.diffuse_color = rgba
    node_inlets[0].default_value = rgba 

#    apply opacity
    node_inlets[4].default_value = opacity

    o.active_material = mat

    # Assign the material to the object
#    if obj.data.materials:
#        obj.data.materials[0] = material
#    else:
#        obj.data.materials.append(material)
        

def animateColor(o,t,rgba):
    
    color_inlet = o.active_material.node_tree.nodes['Principled BSDF'].inputs[0]
    
    color_inlet.default_value = rgba 
    
    color_inlet.keyframe_insert(data_path="default_value", frame = t)


def animate(o,t,field='scale'):
    o.keyframe_insert(field,frame=t)

def create_arrow(radius=.1,rgba=(1,1,1,1)):

    # shaft
    bpy.ops.mesh.primitive_cylinder_add(radius=radius)
    shaft = bpy.context.object
    
    for v in shaft.data.vertices:
        v.co[2]+=shaft.scale.z
        
    applyMaterial(shaft,rgba=rgba)
    
    # arrowhead
    bpy.ops.mesh.primitive_cone_add(radius1=radius*2, radius2=0, depth=0.5)
    arrowhead = bpy.context.object
    
    arrowhead.location.z = shaft.scale.z*2
    
    arrowhead.parent = shaft
    applyMaterial(arrowhead,rgba=rgba)

    return shaft

def setDiameter(o,d):
    o.scale.x = d
    o.scale.y = d

def createText(text,extrusion=.03):
    
    bpy.ops.object.text_add()
    o = bpy.context.object
    
    o.data.body = text
    
    o.data.extrude = extrusion
    
    return o

def generateSphere(name,radius=.1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius)
    sphere = bpy.context.object
    sphere.name = name
    return sphere

def positionSphere(name,pos):
    sphere = bpy.data.objects.get(name)
    sphere.location = pos