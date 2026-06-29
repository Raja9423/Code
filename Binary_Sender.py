import paho.mqtt.client as mqtt
import struct
import time

BROKER = "localhost"
PORT = 1883
TOPIC = "Voltage"

client = mqtt.Client()
client.connect(BROKER, PORT, 60)
client.loop_start()

print("Binary publisher connected")

time.sleep(1)   # allow connection stability

while True:
    Voltage = 30.0   # must be float
    payload = struct.pack("<d", Voltage)   # 8-byte little-endian double
    client.publish(TOPIC, payload)
    print("Sent:", Voltage)
    time.sleep(0.01)
    