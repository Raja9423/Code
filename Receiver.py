import paho.mqtt.client as mqtt
import json

# MQTT broker details
BROKER = "localhost"
PORT = 1883
TOPIC = "Matlab"

# Callback when message is received
def on_message(client, userdata, msg):
   data = json.loads(msg.payload.decode())
   print(f"V={data['V']}, I={data['I']}, F={data['F']}, P={data['P']}")

# Create MQTT client
client = mqtt.Client()

# Assign callback
client.on_message = on_message

# Connect to broker
client.connect(BROKER, PORT, 60)

# Subscribe to topic
client.subscribe(TOPIC)

print("Subscriber connected and waiting for data...")

# Keep listening
client.loop_forever()
