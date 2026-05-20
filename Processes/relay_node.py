from common import *

import json, time

PATH = 'C:\\Users\\redford.hudson\\Desktop\\Projects\\Embryologic Engine\\source\\params.json'

ADDRESSES = {
    'receivers':['SENSOR'],
    'senders':['GFX','SFX']
}

import traceback

class RelayNode(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)
        
        self.ports = {port_type:self.linkPorts(addresses,port_type[:-1],config_level) for port_type,addresses in ADDRESSES.items()}
            
        # CONTEXT ??

    @staticmethod
    def getAddress(address_name):
        return eval(f'{address_name.upper()}_ADDRESS')

    def linkPorts(self,addresses,port_type,config_level):

        '''
        ports = {
            'GFX':{
                'address':'tcp://127.0.0.1:5555',
                'port':<port>
            }
        }
        '''

        ports = {}

        for address_name in addresses:

            address = RelayNode.getAddress(address_name)

            zmq_class = ZMQ_Sender if port_type == 'sender' else ZMQ_Receiver

            ports[address_name] = {
                'address':address,
                'port':zmq_class(address=address, 
                                    config_level=config_level)
            }
            
        return ports

    def connect(self):
        
        for port in (self.ports['receivers'] | self.ports['senders']).values():
            port['port'].thread()

        return True # <- !!! shouldn't be necessary

    def close(self):
        for port in (self.ports['receivers'] | self.ports['senders']).values():
            port['port'].close()

    # override
    def act(self):
        try:
            payload = self.ports['receivers']['SENSOR']['port'].query()

            if payload:
                payload = payload['payload']
                for sender in self.ports['senders'].values():
                    sender['port'].send(payload)
        except Exception as e:
            self.log(f'ERROR: {e} | {traceback.format_exc()}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)
            self.running = False


if __name__ == '__main__':
    configureZMQClient(RelayNode).launch()