import time
import socket
from pythonosc.osc_packet import OscPacket
from pythonosc import dispatcher

from Processes.common import *

AUDIO_BUFFER_SIZE = 4096
SAMPLE_RATE = 48000
WAIT = .1
BPM = 120
SAMPLES_PER_BEAT = SAMPLE_RATE * 60 / BPM

class OSC_Receiver(Node):
    def __init__(self, 
                 reaper_ip='127.0.0.1',
                 reaper_port=9000,
                 config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)
        
        self.reaper_addr = (reaper_ip, reaper_port)

        self.samples = 0

    def connect(self):
        MAX_ATTEMPTS = 3

        for attempt_number in range(MAX_ATTEMPTS):

            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self.sock.bind(self.reaper_addr)
                self.log(f'Connected UDP/OSC socket at: {self.reaper_addr}',
                        msg_type=MsgType.SUCCESS,
                        log_level=LogLevel.DEBUG)
                return True

            except Exception as e:
                self.log(f'Failed attempt {attempt_number} to connect UDP/OSC socket at: {self.reaper_addr} | {e}',
                        msg_type=MsgType.ERROR,
                        log_level=LogLevel.DEBUG)
                time.sleep(.5)

        self.log(f'Failed all attempts to connect UDP/OSC socket. Ur cooked bro',
                msg_type=MsgType.ERROR,
                log_level=LogLevel.DEBUG)

        return False
    
    def close(self):
        try:
            self.sock.close()
            self.log(f'Closed socket',
                    msg_type=MsgType.SUCCESS,
                    log_level=LogLevel.DEBUG)
        except:
            self.log(f'Failed to close socket',
                    msg_type=MsgType.ERROR,
                    log_level=LogLevel.DEBUG)

    def act(self):
        
        try:
            packet_bytes, _ = self.sock.recvfrom(1024)
        except OSError:
            # self.log(f'act().recvfrom(): wtf',
            #         msg_type=MsgType.ERROR,
            #         log_level=LogLevel.DEBUG)
            return

        packet = OscPacket(packet_bytes)
        
        payload = {m.message.address:m.message.params for m in packet.messages}

        self.queue(payload)

import bpy
import traceback

class Middleware(Node):
    def __init__(self, 
                 blenderObj,
                 config_level=LogLevel.VERBOSE) -> None:
        super().__init__(config_level=config_level)

        self.source_port = OSC_Receiver(config_level=LogLevel.INTERPRETED)

        self.sink_port = blenderObj

    def connect(self):
        self.source_port.thread()
        return True

    def close(self):
        self.source_port.close()

    def callback_func(self,time_authoritative):
        try:
            self.sink_port.sendMessage(time_authoritative)
        except:
            error_msg = traceback.format_exc()
            
            self.log(error_msg,
                    msg_type=MsgType.ERROR,
                    log_level=LogLevel.DEBUG)

    def act(self):
        message = self.source_port.query()
        
        if message:
            func = lambda: self.callback_func(message)
            
            bpy.app.timers.register(func)
