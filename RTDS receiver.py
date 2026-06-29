import socket
import struct

RTDS_IP = "10.16.28.91"   # Change to RTDS IP if different machine
RTDS_PORT = 7777

# Create TCP client socket
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print(f"Connecting to {RTDS_IP}:{RTDS_PORT} ...")
sock.connect((RTDS_IP, RTDS_PORT))

print("Connected to RTDS")

while True:
    # Receive 4 bytes (1 float)
    data = sock.recv(5)

    if not data:
        print("Connection closed by RTDS")
        break

    # Convert bytes to float
    value = struct.unpack('f', data)[0]

    print("DCVLTGREF1 =", value)

sock.close()