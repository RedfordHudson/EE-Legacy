import time
import socket
from pythonosc.osc_packet import OscPacket

from Processes.common import *

class OSC_Receiver(Node):
    def __init__(self, 
                 reaper_ip='127.0.0.1',
                 reaper_port=9000,
                 timeout=1,
                 config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)
        
        self.reaper_addr = (reaper_ip, reaper_port)
        self.timeout = timeout

    def connect(self):
        MAX_ATTEMPTS = 3

        for attempt_number in range(MAX_ATTEMPTS):

            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self.sock.bind(self.reaper_addr)

                self.sock.settimeout(self.timeout)

                self.log(f'Connected UDP/OSC socket at: {self.reaper_addr}',
                        msg_type=MsgType.SUCCESS,
                        log_level=LogLevel.DEBUG)
                return True

            except Exception as e:
                self.log(f'Failed attempt {attempt_number} to connect UDP/OSC socket. Trying again',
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

    def query(self):
        
        try:
            packet_bytes, _ = self.sock.recvfrom(1024)
            packet = OscPacket(packet_bytes)
            payload = {m.message.address:m.message.params for m in packet.messages}
            return payload
        except OSError:
            # self.log(f'act().recvfrom(): wtf',
            #         msg_type=MsgType.ERROR,
            #         log_level=LogLevel.DEBUG)
            return
        
    def act(self):
        payload = self.query()
        if payload:
            self.log(payload,msg_type=MsgType.RECEIVING)