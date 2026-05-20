# import importlib
# import Processes.common
# importlib.reload(Processes.common)

from Processes.common import *

import traceback

import bpy

class Beat_Flow(Loggable):
    def __init__(self,config_level=LogLevel.VERBOSE):
        super().__init__(config_level=config_level)

    def logError(self,m):
        self.log(m,
                msg_type=MsgType.ERROR,
                log_level=LogLevel.DEBUG)

    def setup(self):
        pass

    def sendPayload(self,payload):
        time = payload['time'] % 1

        # print(time)

        bpy.data.node_groups["Geometry Nodes"].nodes["Scale Elements"].inputs[2].default_value = time