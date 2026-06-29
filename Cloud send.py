import paho.mqtt.client as mqtt
import time

def on_publish(client, userdata, mid, reason_code, properties=None):
    print("Message published")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.on_publish = on_publish

client.connect("broker.hivemq.com", 1883)

client.loop_start()

client.publish("raja/test", "Hello from laptop")

time.sleep(2)

client.loop_stop()

client.disconnect()

print("Done")