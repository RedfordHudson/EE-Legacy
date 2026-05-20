from enum import Enum, unique

# The @unique decorator ensures no duplicate values in the enum
@unique
class LogLevel(Enum):
    """
    A readable Enum mapping for standard logging levels.
    Levels are ordered by severity (lower value is less severe).
    """
    LOGISTIC = 0
    DEBUG = 1
    INTERPRETED = 2
    VERBOSE = 3

    def passthrough(self,config_level):
        return self.value >= config_level.value
    
@unique
class MsgType(Enum):
    INFO = 'RESET'
    ERROR = 'RED'
    SUCCESS = 'GREEN'
    SENDING = 'BLUE'
    RECEIVING = 'YELLOW'
    ACTING = 'CYAN'
    MAGENTA = 'MAGENTA'

class Loggable:
    def __init__(self,label,config_level=LogLevel.LOGISTIC) -> None:
        self.label=label
        self.config_level=config_level

        self.color_map = {
            'RED': "\033[31m",
            'GREEN': "\033[32m",
            'YELLOW': "\033[33m",
            'BLUE': "\033[34m",
            'MAGENTA': "\033[35m",
            'CYAN': "\033[36m",
            'RESET': "\033[0m",  # reset to default
        }

        self.log(f'Launching with log level: {self.config_level.value}',log_level=LogLevel.LOGISTIC)

    def log(self,msg,log_level=LogLevel.VERBOSE,msg_type=MsgType.INFO):
        # Format: \033[<style>;<fg>;<bg>m

        # statement is not below config log level threshold -> ignore
        if not self.config_level.passthrough(log_level):
            return
        
        color = self.color_map[msg_type.value]
        rst = self.color_map['RESET']

        print(f"{color}[{self.label}] {msg}{rst}")
    
# TCP
HANDS_ADDRESS = "tcp://127.0.0.1:5555"
GYRO_ADDRESS = "tcp://127.0.0.1:5556"
SOUND_ADDRESS = "tcp://127.0.0.1:5557"
VIDEO_ADDRESS = "tcp://127.0.0.1:5558"
SPEECH_ADDRESS = "tcp://127.0.0.1:5559"
SPEECH_RETURN_ADDRESS = "tcp://127.0.0.1:5560"

# ICP
# HANDS_ADDRESS = "ipc:///tmp/hands_bus.ipc"
# SPEECH_ADDRESS = "ipc:///tmp/speech_bus.ipc"
# VIDEO_ADDRESS = "ipc:///tmp/video_bus.ipc"

from abc import ABC, abstractmethod

import queue
import threading

import zmq, time, threading

class Node(Loggable):
    def __init__(self,label,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(label=label,
                         config_level=config_level)

        # thread-safe bridges
        self.mq = queue.Queue()  # Thread-safe queue to hold incoming messages
        self.atomic = {"data": None, "lock": threading.Lock()}

        self.running = True

    @abstractmethod
    def connect(self):
        return True

    # add payload to queue
    def queue(self,payload):

        self.log(f'{payload}',msg_type=MsgType.RECEIVING)

        # mq
        self.mq.put((self.label, payload))

        # atomic
        with self.atomic["lock"]:
            self.atomic["data"] = payload
    
    def query(self,type='MQ',timeout=1):

        payload = None

        if type == 'MQ':

            try:
                # bus, payload = self.mq.get(timeout) <- HANGS INDEFINITELY
                bus, payload = self.mq.get(timeout=timeout)
                # Process the received message here
            except queue.Empty:
                # This block is executed when the timeout is reached
                self.log('Timeout reached, no message in queue')
                # You can add other logic here, like a 'continue' in a loop or housekeeping tasks
            except Exception as e:
                # Catch other potential exceptions for better debugging
                self.log(f'An unexpected error occurred: {e}',log_level=LogLevel.DEBUG)

        elif type == 'ATOMIC':
            
            with self.atomic["lock"]:
                payload = self.atomic["data"]
                self.atomic["data"] = None

        return payload

    @abstractmethod
    def act(self):
        pass

    def close(self):
        self.log('Closing',log_level=LogLevel.LOGISTIC)
        self.running = False

    def stream(self):
        try:
            while self.running:
                self.act()
        except KeyboardInterrupt:
            self.log('Exiting main loop',log_level=LogLevel.LOGISTIC)
            self.running = False
        finally:
            self.close()
    
    # connect -> stream
    def launch(self):
        
        if self.connect():
            self.stream()
        else:
            self.log('Failed to connect',log_level=LogLevel.LOGISTIC,msg_type=MsgType.ERROR)
        
    def thread(self):
        self.thread = threading.Thread(target=self.launch, daemon=True)
        self.thread.start()

class ZMQ_Client(Node):
    def __init__(self,address,label,zmq_context=None,config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(label=label,
                         config_level=config_level)

        self.address = address
        self.label = label

        self.context = zmq_context if zmq_context else zmq.Context()
        self.slave = zmq_context != None

    def connect(self):
        return True

    def stream(self):
        while self.running:
            self.act()
    

    @abstractmethod
    def act(self):
        pass


    def close(self):
        self.running=False

        # buffer to let thread die before closing sockets
        time.sleep(1)

        try:
            self.bus.close()

            if not self.slave:
                self.context.term()

            self.log(f'Closed connection',log_level=LogLevel.LOGISTIC,msg_type=MsgType.SUCCESS)
        except:
            self.log(f'Failed to terminate connection!',log_level=LogLevel.LOGISTIC,msg_type=MsgType.ERROR)

class ZMQ_Sender(ZMQ_Client):
    def __init__(self, address, label, zmq_context=None, config_level=LogLevel.LOGISTIC) -> None:
        super().__init__(address, label, zmq_context, config_level)

    def connect(self):
        
        try:
            self.bus = self.context.socket(zmq.PUB)
            self.bus.bind(self.address)

            self.log(f'Connected to {self.address}',log_level=LogLevel.LOGISTIC,msg_type=MsgType.SUCCESS)

            return True

        except Exception as e:
            self.log(f'Failed to connect to {self.address} | {e}',log_level=LogLevel.LOGISTIC,msg_type=MsgType.ERROR)
            return False
    
    # wait for payload -> send
    def act(self):
        label, payload = self.mq.get()   # blocks until available
        self.send(payload)

    def stampTime(self,payload):
        timestamp = {"timestamp": time.time()}
        return timestamp | payload
    
    def send(self,payload):
        self.log(f'{payload}',msg_type=MsgType.SENDING)

        payload = self.stampTime({'payload':payload})
        self.bus.send_json(payload)

class ZMQ_Receiver(ZMQ_Client):
    def __init__(self, address, label, zmq_context=None, config_level=LogLevel.LOGISTIC, poll_period=0.01) -> None:
        super().__init__(address, label, zmq_context, config_level)

        self.poll_period = poll_period

    def connect(self):
        
        try:
            self.bus = self.context.socket(zmq.SUB)
            self.bus.connect(self.address)
            self.bus.setsockopt_string(zmq.SUBSCRIBE, "")

            self.poller = zmq.Poller()
            self.poller.register(self.bus, zmq.POLLIN)

            self.log(f'Connected to {self.address}',log_level=LogLevel.LOGISTIC,msg_type=MsgType.SUCCESS)

            return True

        except Exception as e:
            self.log(f'Failed to connect to {self.address} | {e}',log_level=LogLevel.LOGISTIC,msg_type=MsgType.ERROR)
            return False

    def act(self):
        events = dict(self.poller.poll(timeout=self.poll_period*1000))  # timeout in ms

        if self.bus in events:
            payload = self.bus.recv_json()

            self.queue(payload)

def configureZMQClient(client_class: Node):

    config_level_index = 0
    config_level = list(LogLevel)[config_level_index]

    import sys
    args = sys.argv
    if len(args) == 2:
        try:
            config_level_index = int(args[1])
            config_level = list(LogLevel)[config_level_index]

        except Exception as e:
            print(f'Usage: python *.py <int:0-3> | {e}')
            return

    instance = client_class(config_level=config_level)
    return instance