# pip install paho-mqtt
import paho.mqtt.client as mqtt
import time
import random
import json

# MQTT broker details
BROKER = "localhost"
PORT = 1883
TOPIC = "python/control"

# Create MQTT client
client = mqtt.Client()

# Connect to broker
client.connect(BROKER, PORT, 60)

print("Publisher connected to broker")

# Publish data continuously
while True:
   data = {
        "V": 230 ,
        "I": 5 ,
        "F": 50 ,
        "P": 1000 
    }
   client.publish(TOPIC, json.dumps(data))
   print("Sending data")
   time.sleep(0.01)  