from Processes.common import *

import importlib

import Blender_OSC_ZMQ.blender_api
importlib.reload(Blender_OSC_ZMQ.blender_api)
import Blender_OSC_ZMQ.blender_api as Blender_API

NODE_TREE = 'Growl Shaper'
NODE_NAME = 'Parametric Mapper'
SOCKET_INDEX = 2

class Sensor_Infuser(Loggable):
    def __init__(self,
                 config_level=LogLevel.INTERPRETED) -> None:
        super().__init__(config_level=config_level)

    def sendPayload(self,payload):
        
        # pointer finger . y-value
        val = payload['payload']['landmarks']['pointer'][1]
        val /= 350
        val = 1 - val
        
        Blender_API.modulate_geom_node_param(NODE_TREE,NODE_NAME,SOCKET_INDEX,val)

        # self.log(f'modulating param to: {val:.2f}',
        #          msg_type=MsgType.INFO,
        #          log_level=LogLevel.VERBOSE)
