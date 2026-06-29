import paho.mqtt.client as mqtt
import struct

BROKER = "localhost"
PORT = 1883
TOPIC = "rtds/data"

def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print("✅ Connected")
        client.subscribe(TOPIC)
    else:
        print("❌ Connection failed")

def on_message(client, userdata, msg):
    try:
        value = struct.unpack('<d', msg.payload)[0]   # LITTLE-ENDIAN
        print("📩 Received:", value)
    except Exception as e:
        print("⚠️ Decode error:", e)


client = mqtt.Client(
    client_id="python_receiver_01",
    protocol=mqtt.MQTTv311
)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
print("📡 Receiver running...")
client.loop_forever()

''
# function y = mqtt_send(V)
# %#codegen
# y = V;   % scalar double
# end

