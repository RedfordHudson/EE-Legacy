from common import *
import mido

# pip install python-rtmidi
# sudo modprobe snd-virmidi

MIDI_PORT = 'VirMIDI 3-0'

class VirtualMIDIPort(Loggable):
    def __init__(self,config_level=LogLevel.LOGISTIC):
        super().__init__(config_level=config_level)

        self.active_notes = {}

    def connect(self):
        
        try:
            self.port = mido.open_output(MIDI_PORT)
            self.log(f'Connected to {MIDI_PORT}',
                     msg_type=MsgType.SUCCESS,
                     log_level=LogLevel.DEBUG)
            return True
        except Exception as e:
            self.log(f'Failed to connect to {MIDI_PORT}! | {e}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)
            return False
        
    def playNote(self,note,is_on=True):
        type = f'note_{'on' if is_on else 'off'}'
        velocity=int(127/2)

        midi_message = mido.Message(type=type,
                                    note=note,
                                    velocity=velocity)
        self.log(f'Sending MIDI: {midi_message}',
                 msg_type=MsgType.SENDING,
                 log_level=LogLevel.INTERPRETED)
        self.port.send(midi_message)
        
    def sendPayload(self,payload):
        
        signal_type = payload['type']

        # disable
        if signal_type in ['reset','flush']:

            if signal_type == 'reset':
                self.log(f'Resetting',
                        log_level=LogLevel.LOGISTIC,
                        msg_type=MsgType.MAGENTA)
            
            for note in self.active_notes.keys():
                self.playNote(note,is_on=False)
                
            self.active_notes = {}

            return
        
        note_events = payload['data']['midi_notes']
        self.handleNoteEvents(note_events)

    def logError(self,m):
        self.log(m,
                msg_type=MsgType.ERROR,
                log_level=LogLevel.DEBUG)
        
    def handleNoteEvents(self,note_events):
        
        for note_event in note_events:
            note,is_on = note_event.values()

            # note is active
            if note in self.active_notes:

                # turn note OFF
                if not is_on:
                    self.playNote(note,is_on=False)
                    del self.active_notes[note]

                # turn note ON 
                else:
                    # self.log(f'Beam.{attached_beam} is disabled, but attached to active Note.{note}',
                    self.logError(f'Note.{note} is already active; cannot activate')

            # note is NOT active
            else:

                # turn note ON
                if is_on:
                    self.playNote(note,is_on=True)
                    self.active_notes[note] = 1

                # turn note OFF
                else:
                    self.logError(f'Note.{note} is not active; cannot deactivate')
    

class ReaperMIDIRelay(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)
        
        self.source_port = ZMQ_Receiver(address=MIDI_RAW_ADDRESS,
                                        config_level=config_level)
        
        self.sink_port = VirtualMIDIPort(config_level=config_level)

    def connect(self):
        self.source_port.thread()
        return self.sink_port.connect()

    def act(self):

        payload = self.source_port.query()

        if payload != None:
            self.sink_port.sendPayload(payload['payload'])

    def close(self):
        self.source_port.close()

if __name__=='__main__':
    configureZMQClient(ReaperMIDIRelay).launch()