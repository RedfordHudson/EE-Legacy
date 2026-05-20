import time, random

from utilities.common import *
from utilities.file_utils import *

from enum import Enum, unique
@unique
class SpeechSignal(Enum):
    FINISHED = 'finished'
    INTERRUPTED = 'interrupted'

class Voice(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC):
        super().__init__(label='Voice',
                         config_level=config_level)
        
        self.voices = getFiles('media/speech')

        self.current_speech = {
            'payload':None,
            'thread':None,
            'interrupt':False
        }

    def connect(self):
        
        self.log('Setting up TTS Model',log_level=LogLevel.DEBUG)

        start = time.time()

        import sounddevice as sd
        import torch

        import TTS
        from TTS.api import TTS as TTS_API
        from TTS.tts.configs.xtts_config import XttsConfig
        from TTS.tts.models.xtts import XttsAudioConfig

        self.log(f'Imported packages in {time.time()-start}s',log_level=LogLevel.DEBUG)
        
        start = time.time()
        
        # torch.serialization.safe_globals([TTS.tts.models.xtts.XttsArgs])
        torch.serialization.add_safe_globals([XttsConfig, XttsAudioConfig])
        torch.serialization.add_safe_globals([TTS.tts.models.xtts.XttsArgs])
        torch.serialization.add_safe_globals([TTS.config.shared_configs.BaseDatasetConfig])

        self.log(f'Added safe globals in {time.time()-start}s',log_level=LogLevel.DEBUG)
        
        start = time.time()
        
        # Now initialize the model
        self.tts = TTS_API("tts_models/multilingual/multi-dataset/xtts_v2", gpu=True)

        self.log(f'Constructed TTS model in {time.time()-start}s',log_level=LogLevel.DEBUG)
        
        self.log('Voice Ready',log_level=LogLevel.LOGISTIC,msg_type=MsgType.SUCCESS)

    def sendPayload(self,payload):

        self.log(payload,log_level=LogLevel.INTERPRETED,msg_type=MsgType.RECEIVING)

        text = payload['speak']

        if self.current_speech['thread'] is not None:
            self.interrupt()

        self.current_speech['payload'] = payload
        self.log(f'speaking: {text}...',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)

        self.waitAsync(text)

    def waitForSignal(self,interval=.1):
        # sd.wait()

        WAIT = 3
        start = time.time()

        text = self.current_speech['payload']['speak']

        while True:

            # finished = sd.wait(timeout=interval)
            # if finished:

            time.sleep(interval)
            if time.time()-start >= WAIT:

                self.log(f'finished speaking: {text} (THREAD)',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
                signal = SpeechSignal.FINISHED
                break

            elif self.current_speech['interrupt']:

                self.log(f'interrupting: {text} (THREAD)',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
                signal = SpeechSignal.INTERRUPTED
                break

            else:
                thread_is_relevant = text == self.current_speech['payload']['speak']
                self.log(f'still speaking: {text}... | {thread_is_relevant}',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)

        self.queue({'signal':signal.value})
        self.current_speech = {
            'payload':None,
            'thread':None,
            'interrupt':False
        }
    
    def waitAsync(self,text):

        print(text)
        self.playback_thread = threading.Thread(target=self.waitForSignal)
        self.playback_thread.start()

    def interrupt(self):
        self.log('interrupting (MAIN)',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
        self.current_speech['interrupt'] = True
        # self.current_speech['thread'].join()
        
    
    def speak(self,voice,text,wait=False):
        
        # voice = random.choice(voices)
        # voice_path = f'{VOICE_DIR}/{voice}'

        audio = self.tts.tts(text=text,
                        speaker_wav=voice,
                        language="en")

        sd.play(audio, self.tts.synthesizer.output_sample_rate)

        self.wait()

            

class SpeechGenerator(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(label='SpeechGenerator', 
                         config_level=config_level)

        self.source_port = ZMQ_Receiver(address=SPEECH_ADDRESS, 
                                        label='Speech Signal Listener', 
                                        config_level=config_level,
                                        poll_period=.1)
        
        self.voice = Voice(config_level=config_level)

        self.sink_port = ZMQ_Sender(address=SPEECH_RETURN_ADDRESS, 
                                        label='Speech Feedback Relay', 
                                        config_level=config_level)

    def connect(self):
        self.source_port.thread()
        # self.sink_port.thread()

        # self.voice.connect()

        return True

    def close(self):
        self.source_port.close()
        # self.sink_port.close()

    def act(self):

        payload = self.source_port.query()

        if payload != None:
            self.voice.sendPayload(payload['payload'])


if __name__ == '__main__':
    speechGenerator = configureZMQClient(SpeechGenerator)
    speechGenerator.launch()