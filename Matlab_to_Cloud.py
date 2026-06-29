import socket
import struct
import json
import paho.mqtt.client as mqtt

# MQTT Configuration
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "matlab/data"

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)

# UDP Receiver
UDP_IP = "0.0.0.0"
UDP_PORT = 5001

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

print("UDP Receiver Started...")
print("Waiting for MATLAB data...\n")

while True:

    data, addr = sock.recvfrom(1024)

    if len(data) == 12:

        Vdc, Vpv, T = struct.unpack('fff', data)

        # Print on Pi terminal
        print(
            f"Vdc={Vdc:.2f} V, "
            f"Vpv={Vpv:.2f} V, "
            f"T={T:.2f}"
        )

        payload = {
            "Vdc": Vdc,
            "Vpv": Vpv,
            "T": T
        }

        mqtt_client.publish(
            MQTT_TOPIC,
            json.dumps(payload)
        )

    else:

        print(
            f"Wrong packet size: {len(data)} bytes"
        )