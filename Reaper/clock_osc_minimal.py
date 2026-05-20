import socket


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 5005))

from pythonosc.osc_packet import OscPacket

try:
    while True:
        packet_bytes, _ = sock.recvfrom(1024)

        packet = OscPacket(packet_bytes)
        samples = packet.messages[0].message.params[0]

        print(samples)
except KeyboardInterrupt:
    print('exiting')