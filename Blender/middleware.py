from Processes.common import *

'''

STEPS TO INSTALL ZMQ IN BLENDER

1. cd C:\Software\blender-4.3.2-windows-x64 (DADMS 140862)\blender-4.3.2-windows-x64\4.3\python\bin
2. python.exe -m pip install pyzmq

'''

class LogStreamer(Loggable):
    def __init__(self,
                 config_level=LogLevel.INTERPRETED) -> None:
        super().__init__(config_level=config_level)

    def sendPayload(self,payload):
        self.log(payload,
                 msg_type=MsgType.RECEIVING,
                 log_level=LogLevel.DEBUG)

import bpy

class BlenderMiddleWare(Node):
    def __init__(self,
                 blenderObj,
                 receiver_type='ZMQ',
                 config_level=LogLevel.INTERPRETED) -> None:

        super().__init__(config_level=config_level)

        self.source_port = BlenderMiddleWare.configureSourcePort(receiver_type,config_level)
        
        self.sink_port = blenderObj

    @staticmethod
    def configureSourcePort(receiver_type,config_level):
        if receiver_type == 'ZMQ':
            return ZMQ_Receiver(address=MIDI_RAW_ADDRESS, 
                                config_level=config_level,
                                poll_period=.1)
        else:
            import Processes.rtmidi_receiver
            import importlib
            importlib.reload(Processes.rtmidi_receiver)
            from Processes.rtmidi_receiver import Virtual_MIDI_Port

            MIDI_PORT = 'VirMIDI 3-0'

            return Virtual_MIDI_Port(midi_port_name=MIDI_PORT, 
                                    config_level=config_level)


    def connect(self):
        self.source_port.thread()
        return True # <- !!! shouldn't be necessary

    def close(self):
        self.source_port.close()

    def act(self):
        payload = self.source_port.query()

        if self.running and payload != None:
            func = lambda: self.sink_port.sendPayload(payload['payload'])

            # graceful exception handling
            # func = lambda: (
            #     self.sink_port.sendPayload(payload['payload'])
            #     if not hasattr(self.sink_port, "error")
            #     else None
            # )

            # THREAD-SAFETY: register sink_port (MIDI_Visualizer) activity in main thread
            bpy.app.timers.register(func)

def stopPreviousThread():

    if 'middleware_thread' in bpy.app.driver_namespace:
        print("[Blender] Stopping existing thread...")
        bpy.app.driver_namespace['middleware_thread']['obj'].running = False

        # THREAD-SAFETY: Wait for thread to terminate
        bpy.app.driver_namespace['middleware_thread']['thread'].join()
        # time.sleep(1)
        print("[Blender] Existing thread terminated. Cleared to start new thread.")

        del bpy.app.driver_namespace['middleware_thread']

def startThread(blenderSink,receiver_type='ZMQ'):

    blenderMiddleWare = BlenderMiddleWare(blenderSink,receiver_type=receiver_type)

    import threading
                    
    thread = threading.Thread(target=blenderMiddleWare.launch, daemon=True)
    thread.start()

    bpy.app.driver_namespace['middleware_thread'] = {
        'obj':blenderMiddleWare,
        'thread':thread
    }

def main(blenderSink,receiver_type='ZMQ',start=True):

    stopPreviousThread()

    if start:
        startThread(blenderSink,receiver_type=receiver_type)

    print('[Blender] Script Finished')

# == [ NOT USED ] ==

# check for zombie threads
def check_threads():
    active_threads = threading.enumerate()
    print(f"Active threads: {len(active_threads)}")
    for t in active_threads:
        print(f"Thread: {t.name}")