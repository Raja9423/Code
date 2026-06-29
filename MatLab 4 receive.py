import paho.mqtt.client as mqtt
import struct

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected")
    client.subscribe("matlab/#")

def on_message(client, userdata, msg):
    try:
        # MQTT sends IEEE-754 double (8 bytes)
        value = struct.unpack("<d", msg.payload)[0]  # big-endian
        print(f"{msg.topic} = {value}")
    except Exception as e:
        print(f"{msg.topic} : decode error -> {e}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)
client.loop_forever()

''
# function [Vout, Iout, Fout, Pout] = mqtt_send4(V, I, F, P)
# %#codegen

# Vout = V;
# Iout = I;
# Fout = F;
# Pout = P;
# end

