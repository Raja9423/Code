import socket
import struct

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 5001))

print("Listening...")

while True:
    data, addr = sock.recvfrom(1024)

    print("Received length:", len(data))   # 👈 MUST check this
    print("Raw data:", data)

    if len(data) == 12:
        values = struct.unpack('fff', data)
        print("Values:", values)
    else:
        print("❌ Wrong packet size")