import time

from utilities.common import LogLevel,Node,ZMQ_Sender,GYRO_ADDRESS,configureZMQClient

class SerialWrapper:
    def __init__(self):
        import serial

        SERIAL_PORT = "/dev/ttyUSB0"
        BAUD = 115200

        self.port = serial.Serial(SERIAL_PORT, BAUD, timeout=0.1)

    def harvestPacket(self):
        return self.port.readline().decode(errors="ignore").strip()

class SerialSurrogate:
    def __init__(self):
        self.FREQUENCY=.5

    def harvestPacket(self):
        time.sleep(self.FREQUENCY)
        return '1,2,3,4,5,6'

class GyroSensor(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(label='Gyro:Sensor',config_level=config_level)

        # self.serial_port = SerialWrapper()
        self.serial_port = SerialSurrogate()
        self.sink_port = ZMQ_Sender(address=GYRO_ADDRESS, label='Serial Relay', config_level=config_level)

        self.seq = 0
        
    def connect(self):
        try:
            self.sink_port.thread()
            return True
        except:
            self.log('Failed to connect',log_level=LogLevel.LOGISTIC,msg_type='error')
            return False

    def close(self):
        self.sink_port.close()

    def act(self):
        raw = self.serial_port.harvestPacket()

        if not raw:
            return
        
        # Expect CSV: ax,ay,az,gx,gy,gz
        try:
            ax,ay,az,gx,gy,gz = [float(x) for x in raw.split(",")]
            payload = {
                "stream":"sensor",
                "topic":"mpu6d",
                # "ts": time.time(),
                "seq": self.seq,
                "payload": {"ax":ax,"ay":ay,"az":az,"gx":gx,"gy":gy,"gz":gz}
            }
            # pub.send_string("sensor " + json.dumps(msg))
            self.seq += 1
        except Exception as e:
            # If ESP sends non-csv text, publish raw line too
            # pub.send_string("sensor " + json.dumps({"stream":"sensor","topic":"raw","ts":time.time(),"seq":self.seq,"payload":{"raw":raw}}))
            self.log('Received non-csv text from ESP32',msg_type='error')
            self.seq += 1
            return

        self.sink_port.queue(payload)
    

if __name__ == '__main__':
    gyroSensor = configureZMQClient(GyroSensor)
    gyroSensor.launch()