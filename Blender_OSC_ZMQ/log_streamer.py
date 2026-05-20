from Processes.common import *

class LogStreamer(Loggable):
    def __init__(self,
                 config_level=LogLevel.VERBOSE) -> None:
        super().__init__(config_level=config_level)

    def sendPayload(self,payload):
        self.log(payload,
                 msg_type=MsgType.RECEIVING,
                 log_level=LogLevel.DEBUG)
