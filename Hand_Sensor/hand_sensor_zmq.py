import sys, pathlib, os
PROJECT_PATH = 'Projects/Embryologic Engine' if os.name == 'nt' else 'Embryologic Engine'
path_to_lib = pathlib.Path(f'~/Desktop').expanduser().resolve() / PROJECT_PATH
sys.path.append(str(path_to_lib))
from Processes.common import *

from hand_sensor_refactored import Hand_Sensor_Refactored

class Hand_Sensor_ZMQ_Wrapper(Hand_Sensor_Refactored):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)

        self.sink_port = ZMQ_Sender(address=SENSOR_ADDRESS, 
                                    config_level=config_level)

    def connect(self):
        return super().connect() and self.sink_port.connect()

    def close(self):
        super().close()
        self.sink_port.close()

    def callback(self,app,frame):
        
        overlayed_frame,landmarks = Hand_Sensor_Refactored.frame_to_landmarks(app,frame)
        if landmarks:
            payload = {'landmarks':landmarks}
            self.sink_port.send(payload)

        return overlayed_frame

if __name__ == '__main__':
    # configureZMQClient(Hand_Sensor_Refactored).launch()
    configureZMQClient(Hand_Sensor_ZMQ_Wrapper,3).launch()