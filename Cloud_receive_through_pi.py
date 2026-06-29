import paho.mqtt.client as mqtt
import json

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected")
    client.subscribe("matlab/data")

def on_message(client, userdata, msg):

    try:

        print("Raw payload:", msg.payload)
        print("Decoded payload:", msg.payload.decode())

        payload = json.loads(msg.payload.decode())

        print("JSON received:", payload)

    except Exception as e:

        print("Error:", e)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.on_connect = on_connect
client.on_message = on_message

client.connect("broker.hivemq.com", 1883, 60)

client.loop_forever()