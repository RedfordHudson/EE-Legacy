AUDIO_BUFFER_SIZE = 4096
SAMPLE_RATE = 48000
WAIT = .1

import sys, os, importlib, pathlib

# clear terminal screen
os.system('cls')
    
# import custom libs
path_to_lib = pathlib.Path('~/Desktop/Projects/Embryologic Engine').expanduser().resolve()
sys.path.append(str(path_to_lib))

import Processes.common
importlib.reload(Processes.common)
from Processes.common import *

class OSC_Receiver_Surrogate(Node):
    def __init__(self, label=None, config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(label, config_level)

        self.samples = 0

    def connect(self):
        return True

    def act(self):
        # payload = {'samples':self.samples}
        self.queue(self.samples)
        self.samples += AUDIO_BUFFER_SIZE
        time.sleep(WAIT)

class Clock(Node):
    def __init__(self, label=None, config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(label, config_level)

        self.source_port = OSC_Receiver_Surrogate(config_level=config_level)

    def connect(self):
        self.source_port.thread()
        return True

    def act(self):
        samples = self.source_port.query()
    
if __name__ == '__main__':
    configureZMQClient(Clock).launch()
        