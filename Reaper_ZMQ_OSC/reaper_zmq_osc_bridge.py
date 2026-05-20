import sys, pathlib, os
PROJECT_PATH = 'Projects/Embryologic Engine' if os.name == 'nt' else 'Embryologic Engine'
path_to_lib = pathlib.Path(f'~/Desktop').expanduser().resolve() / PROJECT_PATH
sys.path.append(str(path_to_lib))
from Processes.common import *

from Processes.common import *
from pythonosc import udp_client

import importlib
import reaper_plugin_chain
importlib.reload(reaper_plugin_chain)
from reaper_plugin_chain import Reaper_Plugin_Chain

class OSC_Sender(Loggable):
    def __init__(self,
                reaper_ip='127.0.0.1',
                reaper_port=8000,
                config_level=LogLevel.LOGISTIC):
        super().__init__(config_level=config_level)
    
        # OSC UDP socket
        self.reaper_ip = reaper_ip
        self.reaper_port = reaper_port
    
    def connect(self):
        try:
            # self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            self.client = udp_client.SimpleUDPClient("127.0.0.1", 8000)
            self.log(f'Connected UDP/OSC socket',
                     msg_type=MsgType.SUCCESS,
                     log_level=LogLevel.DEBUG)

        except Exception as e:
            self.log(f'Failed to connect UDP/OSC socket| {e}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)

    
    def send(self,payload):
        self.log(payload,msg_type=MsgType.SENDING)

        for address,params in payload:
            self.client.send_message(address,params)

class Reaper_ZMQ_OSC_Bridge(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)

        self.source_port = ZMQ_Receiver(address=SENSOR_ADDRESS,
                                        config_level=config_level)
        
        self.modifier = Reaper_Plugin_Chain(config_level=config_level)

        self.sink_port = OSC_Sender(config_level=config_level)

    def connect(self):
        self.source_port.connect()
        self.sink_port.connect()
        return True

    def close(self):
        self.source_port.close()
        # self.sink_port.close()

    def act(self):
        payload = self.source_port.query()
        if payload:
            payload = self.modifier.processPayload(payload)
            self.sink_port.send(payload)


if __name__ == '__main__':
    configureZMQClient(Reaper_ZMQ_OSC_Bridge).launch()
