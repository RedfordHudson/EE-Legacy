try:
    from Processes.common import *
except:
    from common import *
import mido
import bpy

# pip install python-rtmidi
# sudo modprobe snd-virmidi

MIDI_PORT = 'VirMIDI 3-0'

class Virtual_MIDI_Port(Node):
    def __init__(self,
                 blenderObj,
                 midi_port_name=MIDI_PORT,
                 config_level=LogLevel.LOGISTIC):
        super().__init__(config_level=config_level)

        self.sink_port = blenderObj
        self.midi_port_name = midi_port_name

    def connect(self):
        
        try:
            self.port = mido.open_input(self.midi_port_name,callback=self.act)
            self.log(f'Connected to {self.midi_port_name}',
                     msg_type=MsgType.SUCCESS,
                     log_level=LogLevel.DEBUG)
            return True
        except Exception as e:
            self.log(f'Failed to connect to {self.midi_port_name}! | {e}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)
            return False
        
    def close(self):
        self.port.close()
        
    def act(self,midi_message):

        if midi_message.type not in ['note_on','note_off']:
            self.log(f'Received MIDI message with unusual type: {midi_message}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)
            return

        payload = {
            'note':midi_message.note,
            'is_on':midi_message.type == 'note_on' and midi_message.velocity > 0
        }

        if self.running and payload != None:
            func = lambda: self.sink_port.sendPayload(payload)
            bpy.app.timers.register(func)
        
    def stream(self):
        try:
            while self.running:
                pass
        except KeyboardInterrupt:
            self.log('Exiting main loop',log_level=LogLevel.LOGISTIC)
            self.running = False
        finally:
            self.close()

def stopPreviousThread():

    if 'middleware_thread' in bpy.app.driver_namespace:
        print("[Blender] Stopping existing thread...")
        bpy.app.driver_namespace['middleware_thread']['obj'].running = False

        # THREAD-SAFETY: Wait for thread to terminate
        bpy.app.driver_namespace['middleware_thread']['thread'].join()
        # time.sleep(1)
        print("[Blender] Existing thread terminated. Cleared to start new thread.")

        del bpy.app.driver_namespace['middleware_thread']


def startThread(blenderSink):

    blenderMiddleWare = Virtual_MIDI_Port(blenderSink,config_level=LogLevel.DEBUG)

    import threading
                    
    thread = threading.Thread(target=blenderMiddleWare.launch, daemon=True)
    thread.start()

    bpy.app.driver_namespace['middleware_thread'] = {
        'obj':blenderMiddleWare,
        'thread':thread
    }

def main(blenderSink,start=True):

    stopPreviousThread()

    if start:
        startThread(blenderSink)

    print('[Blender] Script Finished')
