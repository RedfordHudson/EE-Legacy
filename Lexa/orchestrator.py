from utilities.common import *

from lexa import Lexa

class Orchestrator(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(label='Orchestrator', 
                         config_level=config_level)
        
        self.lexa = Lexa(config_level=config_level)

        self.ports = {
            'handDetector':ZMQ_Receiver(address=HANDS_ADDRESS, 
                                        label='Hand Listener', 
                                        config_level=config_level,
                                        poll_period=.1),
            # 'soundGenerator':ZMQ_Sender(address=SOUND_ADDRESS,
            #                         label='Sound Relay',
            #                         config_level=config_level),
            'videoGenerator':ZMQ_Sender(address=VIDEO_ADDRESS,
                                    label='Video Relay',
                                    config_level=config_level)
        }

    def connect(self):
        self.lexa.connect()

        for port in self.ports.values():
            port.thread()

        return True

    def close(self):
        for port in self.ports.values():
            port.close()

    def act(self):
        in_payload = self.ports['handDetector'].query(type='ATOMIC')

        if in_payload is None:
            in_payload = {'payload':{}}
        
        out_payload = self.lexa.process(in_payload)

        self.log(out_payload)
        
        for port_type in ['speech','video']:
            port_type_payload = out_payload[port_type]
            if port_type_payload is not None:
                self.ports[f'{port_type}Generator'].send(port_type_payload)


if __name__ == '__main__':
    orchestrator = configureZMQClient(Orchestrator)
    orchestrator.launch()
