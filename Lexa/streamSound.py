from utilities.common import *

import sounddevice as sd
import soundfile as sf
import numpy as np
import time

class MediaLoader:
    def __init__(self):
        self.DIR = 'media/sound'

    def loadMediaBank(self):
        media_bank = {

        }

        return media_bank

class SoundPlayer(Loggable):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(label='SoundPlayer',
                         config_level=config_level)

        self.media_bank = MediaLoader().loadMediaBank()

    @staticmethod
    def playSound(path,wait=False):

        # Load entire file into memory
        data, samplerate = sf.read(path, dtype="float32")
        
        sd.play(data, samplerate)

        if wait:
            sd.wait()

    def sendPayload(self,payload):
        for sfx_name in payload['sfx']:
            self.log(f'Playing SFX: {sfx_name}',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
            return
            path = self.media_bank[sfx_name]
            SoundPlayer.playSound(path)

class SoundGenerator(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(label='SoundGenerator', 
                         config_level=config_level)

        self.source_port = ZMQ_Receiver(address=SOUND_ADDRESS, 
                                        label='Sound Signal Listener', 
                                        config_level=config_level,
                                        poll_period=.1)
        
        self.sink_port = SoundPlayer(config_level=config_level)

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
    soundGenerator = configureZMQClient(SoundGenerator)
    soundGenerator.launch()