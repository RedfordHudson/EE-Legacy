import bpy

from Processes.common import *

class LogStreamer(Loggable):
    def __init__(self,
                 config_level=LogLevel.INTERPRETED) -> None:
        super().__init__(config_level=config_level)

    def sendPayload(self,payload):
        self.log(payload,
                 msg_type=MsgType.RECEIVING,
                 log_level=LogLevel.DEBUG)

def stopPreviousThread():

    if 'middleware_thread' in bpy.app.driver_namespace:
        print("[Blender] Stopping existing thread...")
        bpy.app.driver_namespace['middleware_thread']['obj'].running = False

        # THREAD-SAFETY: Wait for thread to terminate
        bpy.app.driver_namespace['middleware_thread']['thread'].join()
        # time.sleep(1)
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
