import time
import socket
from pythonosc.osc_packet import OscPacket

from Processes.common import *

AUDIO_BUFFER_SIZE = 4096
SAMPLE_RATE = 48000
WAIT = .1
BPM = 120
SAMPLES_PER_BEAT = SAMPLE_RATE * 60 / BPM

class OSC_Receiver(Node):
    def __init__(self, 
                 reaper_ip='127.0.0.1',
                 reaper_port=5005,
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

    def act(self):
        
        try:
            packet_bytes, _ = self.sock.recvfrom(1024)
        except OSError:
            # self.log(f'act().recvfrom(): wtf',
            #         msg_type=MsgType.ERROR,
            #         log_level=LogLevel.DEBUG)
            return

        packet = OscPacket(packet_bytes)
        samples = packet.messages[0].message.params[0]

        payload = {'samples':samples}
        self.queue(payload)
        self.samples += AUDIO_BUFFER_SIZE
        time.sleep(WAIT)

class Clock(Loggable):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)

        self.lastSamples = 0
        self.lastUpdate = time.monotonic()

        self.last_dt = -1
        
        self.beat_counter = BeatCounter(config_level=config_level)

    def updateFromOsc(self,samples):
        
        self.log(f'[Authoritative] Samples: {samples} | Time: {Clock.samples_to_time(samples):.2f}',
                 msg_type=MsgType.RECEIVING)
        
        self.lastSamples = samples
        self.lastUpdate = time.monotonic()

    @staticmethod
    def samples_to_time(samples):
        return samples / SAMPLE_RATE

    @staticmethod
    def samples_to_beat(samples):
        return samples / SAMPLES_PER_BEAT
    
    def interpolateSamples(self):
        dt = time.monotonic() - self.lastUpdate
        
        if dt == self.last_dt:
            return
        
        self.last_dt = dt

        interpolated_samples = self.lastSamples + dt * SAMPLE_RATE
        
        if not interpolated_samples:
            return

        interpolated_time = Clock.samples_to_time(interpolated_samples)
        interpolated_beat = Clock.samples_to_beat(interpolated_samples)

        new_beat = self.beat_counter.checkBeat(interpolated_beat)
        
        self.log(f'[Interpolated] Samples: {interpolated_samples:.0f} | Time: {interpolated_time:.2f} | Beat: {interpolated_beat:.0f} | New Beat: {new_beat}',
                msg_type=MsgType.ACTING)
        
        return {
            'samples':interpolated_samples,
            'time':interpolated_time,
            'beat':interpolated_beat,
            'new_beat':new_beat
        }
    
class BeatCounter(Loggable):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)

        self.last_beat = 0

    def checkBeat(self,beat):
        beat = int(beat)
        new_beat = self.last_beat != beat

        if new_beat:
            self.last_beat = beat

        return new_beat

import bpy
import traceback

class Middleware(Node):
    def __init__(self, 
                 blenderObj,
                 config_level=LogLevel.VERBOSE) -> None:
        super().__init__(config_level=config_level)

        self.source_port = OSC_Receiver(config_level=LogLevel.INTERPRETED)

        self.clock = Clock(config_level=config_level)

        self.sink_port = blenderObj

    def connect(self):
        self.source_port.thread()
        return True

    def close(self):
        self.source_port.close()

    def callback_func(self,time_authoritative):
        try:
            self.sink_port.sendTime(time_authoritative)
        except:
            error_msg = traceback.format_exc()
            
            self.log(error_msg,
                    msg_type=MsgType.ERROR,
                    log_level=LogLevel.DEBUG)

    def act(self):
        time_authoritative = self.source_port.query(type='ATOMIC')
        
        if time_authoritative:
            func = lambda: self.callback_func(time_authoritative)
            
            bpy.app.timers.register(func)
