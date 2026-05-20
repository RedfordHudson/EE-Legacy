try:
    from Processes.common import *
except:
    from common import *
import mido

# pip install python-rtmidi
# sudo modprobe snd-virmidi

MIDI_PORT = 'VirMIDI 3-0'

class Virtual_MIDI_Port(Node):
    def __init__(self,
                 midi_port_name=MIDI_PORT,
                 config_level=LogLevel.LOGISTIC):
        super().__init__(config_level=config_level)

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
            'payload':{
                'type':'event',
                'data':{
                    'midi_notes':[
                        {
                            'note':midi_message.note,
                            'is_on':midi_message.type == 'note_on' and midi_message.velocity > 0
                        }
                    ]
                }
            }
        }

        self.queue(payload)
        
    def stream(self):
        try:
            while self.running:
                pass
        except KeyboardInterrupt:
            self.log('Exiting main loop',log_level=LogLevel.LOGISTIC)
            self.running = False
        finally:
            self.close()

        
if __name__=='__main__':
    configureZMQClient(Virtual_MIDI_Port).launch()