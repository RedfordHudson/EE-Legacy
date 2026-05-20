import sys, pathlib
path_to_lib = pathlib.Path('~/Desktop/Embryologic Engine').expanduser().resolve()
sys.path.append(str(path_to_lib))
from Processes.common import *

class Reaper_Plugin_Chain(Loggable):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)
    
        self.fx_mapper = {
            'amplitude':382,
            'detune':395,
            'highpass':495
        }

        
        # ZMQ (input): {'track': 1, 'fx': 1, 'param': 497, 'value': 0.75}
        # pseudo (output): FX_PARAM_VALUE /track/1/fx/1/fxparam/{reaper_index+1}/value 0.75

    @staticmethod
    def modulateFXParam(reaper_param_index,val):
        address = f'/track/1/fx/1/fxparam/{reaper_param_index+1}/value'
        return (address,val)

    def processPayload(self,payload):
        val = payload['payload']['landmarks']['pointer'][1]
        val /= 350
        val = 1 - val

        message = Reaper_Plugin_Chain.modulateFXParam(119,val)

        return [message]