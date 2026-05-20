from common import *

import numpy as np

# suppress irrelevant pygame warning
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="pygame.pkgdata")

import pygame

# Define constants
SAMPLE_RATE = 44100  # Sample rate for pygame
NOTE_DURATION = 0.5  # Default duration of each note in seconds
BASE_FREQUENCY = 440.0  # Frequency of A4 (MIDI note 69)

class AudioEngine(Loggable):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)

        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        self.active_notes = {}

    @staticmethod
    def midi_note_to_frequency(note):
        """
        Convert MIDI note number to frequency in Hz.
        Formula: f = 440 * (2 ** ((note - 69) / 12))
        """
        return BASE_FREQUENCY * (2 ** ((note - 69) / 12))

    @staticmethod
    def generate_sine_wave(frequency, duration, sample_rate):
        """
        Generate a sine wave for the given frequency and duration.
        """
        n_samples = int(sample_rate * duration)
        t = (2 * np.pi * frequency) * np.arange(n_samples) / sample_rate
        wave = np.sin(t)
        wave = (wave * 32767).astype(np.int16)  # Scale to 16-bit PCM
        wave = np.column_stack((wave, wave))  # Duplicate mono data for stereo
        return pygame.sndarray.make_sound(wave)
    
    @staticmethod
    def playSound(note):
        frequency = AudioEngine.midi_note_to_frequency(note)
        sound = AudioEngine.generate_sine_wave(frequency, NOTE_DURATION, SAMPLE_RATE)
        sound.play(-1)
        return sound

    def sendPayload(self,payload):
        
        signal_type = payload['type']

        # disable
        if signal_type in ['reset','flush']:

            if signal_type == 'reset':
                self.log(f'Resetting',
                        log_level=LogLevel.LOGISTIC,
                        msg_type=MsgType.MAGENTA)
            
            for note in self.active_notes:
                self.active_notes[note].stop()
                
            self.active_notes = {}

            return
        
        note_events = payload['data']['midi_notes']
        
        for note_event in note_events:
            note = note_event['note']
            is_on = note_event['on']
            
            if is_on:  
                if note not in self.active_notes:  
                    self.active_notes[note] = AudioEngine.playSound(note)
            else:  
                if note in self.active_notes:
                    self.active_notes[note].stop()
                    del self.active_notes[note]

class MIDI_Player(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)

        self.source_port = ZMQ_Receiver(address=MIDI_RAW_ADDRESS, 
                                        config_level=config_level,
                                        poll_period=.1)
        
        self.sink_port = AudioEngine(config_level=config_level)

    def connect(self):
        self.source_port.thread()
        # self.sink_port.connect()

        return True

    def close(self):
        self.source_port.close()
        # self.sink_port.close()

    def act(self):

        payload = self.source_port.query()

        if payload != None:
            self.sink_port.sendPayload(payload['payload'])


if __name__ == '__main__':
    configureZMQClient(MIDI_Player).launch()