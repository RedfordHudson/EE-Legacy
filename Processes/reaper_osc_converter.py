import socket
import struct
from common import *

class OSCSink(Loggable):
    def __init__(self,
                reaper_ip='127.0.0.1',
                reaper_port=8000,
                config_level=LogLevel.LOGISTIC):
        super().__init__(config_level=config_level)
    
        # OSC UDP socket
        self.reaper_addr = (reaper_ip, reaper_port)

        self.fx_mapper = {
            'amplitude':382,
            'detune':395,
            'highpass':495
        }
    
    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.log(f'Connected UDP/OSC socket',
                     msg_type=MsgType.SUCCESS,
                     log_level=LogLevel.DEBUG)

        except Exception as e:
            self.log(f'Failed to connect UDP/OSC socket| {e}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)

    
    def send(self,payload):
        osc_payload = self._process_payload(payload)

        if osc_payload != None:
            self.sock.sendto(osc_payload, self.reaper_addr)

    def _build_osc_message(self, path: str, values: float) -> bytes:
        """
        Build a minimal OSC message for a float value.
        OSC format: /path\0\0\0 ,f\0\0 <float32>
        """
        # Address, padded to 4 bytes
        addr_bytes = path.encode('utf-8')
        addr_bytes += b'\0' * ((4 - len(addr_bytes) % 4) % 4)

        # Type tag: ,f (float)
        # type_bytes = b',f\x00\x00'

        # Type tag: ',' followed by 'f' for each float, padded to 4 bytes
        type_tag = ',' + 'f' * len(values)
        type_bytes = type_tag.encode('utf-8')
        type_bytes += b'\0' * ((4 - len(type_bytes) % 4) % 4)
        
        # Pack all floats in big-endian

        # 32-bit big-endian float
        # float_bytes = struct.pack('>f', value)
        float_bytes = b''.join(struct.pack('>f', v) for v in values)

        return addr_bytes + type_bytes + float_bytes
    
    @staticmethod
    def stringify(path,value):
        return f'FX_PARAM_VALUE {path}/{value}'
    
    def _process_payload(self, payload):

        '''
        ZMQ (input): {'track': 1, 'fx': 1, 'param': 497, 'value': 0.75}
        pseudo (output): FX_PARAM_VALUE /track/1/fx/1/fxparam/497/value/0.75
        OSC (output): b'/track/1/fx/1/fxparam/497/value\x00,f\x00\x00?@\x00\x00'

        why pseudo =/= OSC?
        - omit FX_PARAM_VALUE:
        - only the path/address is sent, and reaper uses its active .ReaperOSC config file to map that address to a key word, which in turn is mapped to some action
        - /0.75 -> \x00,f\x00\x00?@\x00\x00 ?
        - \x00 = null-padding to a 4-byte boundary for OSC path
        - ,f\x00\x00 type tag
        - ?@\x00\x00 = float binary encoding of value
            - 32-bit big-endian IEEE-754 float

        test in terminal:
        sudo apt install liblo-tools
        oscsend localhost 8000 /track/1/fx/1/fxparam/497/value f 0.75
        '''

        payload = payload['fx_param']

        try:
            # increment param index; param_index(reaper) = 1 + param_index(OSC)
            # path = f"/track/{payload['track']}/fx/{payload['fx']}/fxparam/{payload['param']+1}/value"

            fx_indices = ','.join(str(self.fx_mapper[fx_index]+1) for fx_index in payload.keys())
            fx_values = [float(fx_value) for fx_value in payload.values()]

            path = f"/track/1/fx/1/fxparam/{fx_indices}/value"
            # value = float(payload['highpass'])

            # oscsend localhost 8000 /track/1/fx/1/fxparam/496/value f 0.75
            self.log(f'{OSCSink.stringify(path,fx_values)}',
                        msg_type=MsgType.SENDING,
                        log_level=LogLevel.VERBOSE)

            return self._build_osc_message(path, fx_values)
        except KeyError as e:
            self.log(f"Invalid payload keys: {e}",
                        msg_type=MsgType.ERROR,
                        log_level=LogLevel.DEBUG)
            return None


class ReaperOSCConverter(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(config_level=config_level)

        self.source_port = ZMQ_Receiver(address=SFX_ADDRESS,
                                        config_level=config_level)
        self.sink_port = OSCSink(config_level=config_level)

    def connect(self):
        self.source_port.thread()
        self.sink_port.connect()
        return True

    def close(self):
        self.source_port.close()
        # self.sink_port.close()

    def act(self):
        payload = self.source_port.query()
        if payload:
            self.sink_port.send(payload)


if __name__ == '__main__':
    configureZMQClient(ReaperOSCConverter).launch()
