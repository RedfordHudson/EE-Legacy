import importlib

import Processes.common
importlib.reload(Processes.common)
from Processes.common import *

import Blender_OSC_ZMQ.osc_receiver
importlib.reload(Blender_OSC_ZMQ.osc_receiver)
from Blender_OSC_ZMQ.osc_receiver import OSC_Receiver

import Blender_OSC_ZMQ.blender_api
importlib.reload(Blender_OSC_ZMQ.blender_api)
import Blender_OSC_ZMQ.blender_api as Blender_API

import traceback

class Bridge(Node):
    def __init__(self, 
                 source_port,
                 sink_port,
                 config_level=LogLevel.INTERPRETED) -> None:
        super().__init__(config_level=config_level)

        # self.source_port = OSC_Receiver(config_level=LogLevel.INTERPRETED)

        self.source_port = source_port
        self.sink_port = sink_port

    def connect(self):
        return self.source_port.connect()

    def close(self):
        self.source_port.close()

    def callback_func(self,payload):
        try:
            self.sink_port.sendPayload(payload=payload)
        except:
            error_msg = traceback.format_exc()
            
            self.log(error_msg,
                    msg_type=MsgType.ERROR,
                    log_level=LogLevel.DEBUG)

    def act(self):
        # if type(self.source_port) == ZMQ_Receiver:
        #     payload = self.source_port.query(type='ATOMIC')
        # else:
        payload = self.source_port.query()
        
        if payload:
            func = lambda: self.callback_func(payload)
            
            # bpy.app.timers.register(func)
            Blender_API.register_func(func)

class Control_Bridge(Bridge):
    
    def __init__(self, 
                 control_sink,
                 config_level=LogLevel.LOGISTIC) -> None:
        
        source_port = ZMQ_Receiver(address=SENSOR_ADDRESS,
                                    config_level=config_level)
        
        super().__init__(source_port=source_port,
                         sink_port=control_sink,
                         config_level=config_level)

class OSC_Bridge(Bridge):
    
    def __init__(self, 
                 clock_sink,
                 config_level=LogLevel.LOGISTIC) -> None:
        
        source_port=OSC_Receiver(reaper_ip='127.0.0.1',
                                 reaper_port=9000,
                                 timeout=.01,
                                 config_level=config_level)
        
        super().__init__(source_port=source_port,
                         sink_port=clock_sink,
                         config_level=config_level)

class Middleware(Node):
    def __init__(self, 
                 control_sink,
                 clock_sink,
                 config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)

        self.control_bridge = Control_Bridge(control_sink=control_sink,
                                     config_level=config_level)

        self.osc_bridge = OSC_Bridge(clock_sink=clock_sink,
                                     config_level=config_level)
    
    def connect(self):
        return self.control_bridge.connect()
        return self.control_bridge.connect() and self.osc_bridge.connect()

    def close(self):
        self.control_bridge.close()
        # self.osc_bridge.close()

    def act(self):
        self.control_bridge.act()
        # self.osc_bridge.act()

class Middleware_Wrapper(Middleware):
    def __init__(self):

        # from Blender_OSC_ZMQ.log_streamer import LogStreamer
        
        import Blender_OSC_ZMQ.sensor_infuser
        importlib.reload(Blender_OSC_ZMQ.sensor_infuser)
        from Blender_OSC_ZMQ.sensor_infuser import Sensor_Infuser

        from Blender_OSC_ZMQ.synchronizer import Sychronizer

        super().__init__(control_sink=Sensor_Infuser(config_level=LogLevel.VERBOSE),
        # super().__init__(control_sink=LogStreamer(config_level=LogLevel.VERBOSE),
                         clock_sink=Sychronizer(config_level=LogLevel.INTERPRETED),
                         config_level=LogLevel.VERBOSE)