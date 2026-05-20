import sys, importlib, pathlib, os

# import ..Processes.common
if os.name == 'nt':  # Windows
    DIR = pathlib.Path('~/Desktop/Projects/Embryologic Engine').expanduser().resolve()
else:  # Unix/Linux/Mac
    DIR = pathlib.Path('~/Desktop/Embryologic Engine').expanduser().resolve()

sys.path.append(str(DIR / 'Processes'))

import common
importlib.reload(common)
from common import *


# ADDRESSES = ['GFX','SFX']

class Orchestrator(Node):
    def __init__(self,addresses=[],
                 config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)

        self.addresses = addresses
        
        self.readers = {
            address_name:{
                'address':eval(f'{address_name.upper()}_ADDRESS'),
            } for address_name in addresses
        }
        
        for address_name in addresses:
            address = self.readers[address_name]['address']
            self.readers[address_name]['port'] = ZMQ_Receiver(address=address, 
                                        config_level=config_level,
                                        poll_period=.1)

    def connect(self):
        
        for port in self.readers.values():
            port['port'].thread()

        return True # <- !!! shouldn't be necessary

    def close(self):
        for port in self.readers.values():
            port['port'].close()

    def readSignalFromBus(self,address):

        payload = self.readers[address]['port'].query(type='ATOMIC')

        params = {}

        receiving_signal = payload != None

        if receiving_signal:
            try:
                params = payload['payload']['data']['params']
            except:
                print(f'Error: cannot parse payload: {payload}')
                params=None

        return {
            'params':params,
            'receiving_signal':receiving_signal
        }
    
    def readAllSignals(self):
        return {
            address:self.readSignalFromBus(address)
            for address in self.addresses
        }