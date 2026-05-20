import bpy

# == [ THREAD SAFETY ] ==

def register_func(func):
    bpy.app.timers.register(func)

def stopPreviousThread():

    if 'middleware_thread' in bpy.app.driver_namespace:
        print("[Blender] Stopping existing thread...")

        # bpy.app.driver_namespace['middleware_thread']['obj'].running = False
        bpy.app.driver_namespace['middleware_thread']['obj'].terminate()

        # THREAD-SAFETY: Wait for thread to terminate
        bpy.app.driver_namespace['middleware_thread']['thread'].join()
        
        import time
        
        time.sleep(1)
        print("[Blender] Existing thread terminated. Cleared to start new thread.")

        del bpy.app.driver_namespace['middleware_thread']

def startThread(thread_obj):

    import threading
                    
    thread = threading.Thread(target=thread_obj.launch, daemon=True)
    thread.start()

    bpy.app.driver_namespace['middleware_thread'] = {
        'obj':thread_obj,
        'thread':thread
    }

def main(thread_obj,start=True):

    stopPreviousThread()

    if start:
        startThread(thread_obj)

    print('[Blender] Script Finished')

# == [ CLOCK ] ==

def get_FPS():
    return bpy.context.scene.render.fps

def set_FPS(fps):
    bpy.context.scene.render.fps = fps

def get_frame():
    return bpy.context.scene.frame_current

def set_frame(frame=bpy.context.scene.frame_start):
    bpy.context.scene.frame_set(frame)

def start_playback():
    bpy.ops.screen.animation_play()
    
def stop_playback():
    bpy.ops.screen.animation_cancel(restore_frame=False) 


# == [ GEOMETRY NODES ] ==

def modulate_geom_node_param(node_tree,node_name,socket_index,val):
    bpy.data.node_groups[node_tree].nodes[node_name].inputs[socket_index].default_value = val

