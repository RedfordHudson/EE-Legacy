from common import *
import time

from mido import MidiFile

TICKS_PER_QUARTER_NOTE = 480

class MIDI_Parser(Loggable):
    def __init__(self,
                 MIDI_path='../Source/MIDI/toto-africa.mid',
                 index_start=0,
                 config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level)

        self.events = MIDI_Parser.parse_MIDI_file(MIDI_path)
        self.index = index_start

    @staticmethod
    def getTempo(midi):
        return [m for m in midi.tracks[0] if m.type=='set_tempo'][0].tempo
        
    def parse_MIDI_file(MIDI_path):
        midi = MidiFile(MIDI_path)

        tempo = MIDI_Parser.getTempo(midi)

        events = []

        ticks_per_second = midi.ticks_per_beat / (tempo / 1_000_000)
        print(f'Tempo: {tempo}, t/b: {midi.ticks_per_beat}, t/s: {ticks_per_second}')

        def ticks_to_seconds(ticks):
            return ticks / ticks_per_second
        
        for i,m in enumerate(midi.tracks[1]):

            if not m.type in ['note_on','note_off','control_change']:
                continue

            data = {
                'index':i,
                'time_ticks':m.time,
                'time_seconds':ticks_to_seconds(m.time)
            }

            # syncopation bug solution: handle control_change messages
            if m.type == 'control_change':
                continue

                if m.time == 0:
                    continue
                
                payload = {
                    'type':'flush',
                    'data':data
                }

                events.append(payload)

            else:
                note_on = m.type == 'note_on' and m.velocity > 0

                note_event = {
                    'note':m.note,
                    'on':note_on
                }

                if m.time == 0 and len(events)>0 and 'midi_notes' in events[-1]['data']:
                    events[-1]['data']['midi_notes'].append(note_event)
                else:
                    payload = {
                        'type':'event',
                        'data': data | {
                            'midi_notes':[note_event]
                        }
                    }
                    events.append(payload)

        return events

    def popEvent(self):

        event = self.events[self.index]

        self.index += 1
        if self.index >= len(self.events):
            self.index = 0

        return event

RESET_SIGNAL = {'type':'reset'}

class MIDI_Controller(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)

        self.source_port = MIDI_Parser(index_start=2)
        
        self.sink_port = ZMQ_Sender(address=MIDI_RAW_ADDRESS,
                                    suppress_unchanging_messages=False,
                                    config_level=config_level)
        
        self.index = 0
        
    def connect(self):
        self.sink_port.connect()
        return True
    
    def close(self):
        self.log(f'Closing',
                 log_level=LogLevel.LOGISTIC,
                 msg_type=MsgType.MAGENTA)
        
        self.sink_port.send(RESET_SIGNAL)

    def act(self):
        
        event = self.source_port.popEvent()

        wait_time = event['data']['time_seconds']

        self.log(f'Waiting for {wait_time}s',
                 log_level=LogLevel.VERBOSE,
                 msg_type=MsgType.ACTING)
        time.sleep(wait_time)
        
        self.sink_port.send(event)

if __name__ == '__main__':
    configureZMQClient(MIDI_Controller).launch()