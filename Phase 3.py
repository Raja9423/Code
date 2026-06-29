import paho.mqtt.client as mqtt
import struct
import pandas as pd
import joblib
import time
from collections import deque

# -----------------------------
# 1. LOAD MODEL
# -----------------------------
model_path = "C:/Users/Admin/OneDrive/Desktop/P1/fault_model_multiclass.pkl"
model = joblib.load(model_path)

print("Model loaded")

# -----------------------------
# 2. SETTINGS
# -----------------------------
IGNORE_TIME = 0.2       # Ignore initial transient (seconds)
STABILITY_COUNT = 5     # Same prediction needed

# Label mapping
label_map = {
    0: "NORMAL",
    1: "A-G",
    2: "B-G",
    3: "C-G",
    4: "A-B",
    5: "B-C",
    6: "C-A",
    7: "3-PHASE"
}

current_sample = {}
prediction_buffer = deque(maxlen=STABILITY_COUNT)

# -----------------------------
# 3. MQTT CALLBACKS
# -----------------------------
def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected to MQTT")
    client.subscribe("rtds/#")

def on_message(client, userdata, msg):
    global current_sample, prediction_buffer

    try:
        value = struct.unpack("<d", msg.payload)[0]
        topic = msg.topic.split("/")[-1]

        current_sample[topic] = value

        # Wait for full sample
        if all(k in current_sample for k in [
            "Vrms_a", "Vrms_b", "Vrms_c",
            "Irms_a", "Irms_b", "Irms_c",
            "time"
        ]):

            Va = current_sample["Vrms_a"]
            Vb = current_sample["Vrms_b"]
            Vc = current_sample["Vrms_c"]

            Ia = current_sample["Irms_a"]
            Ib = current_sample["Irms_b"]
            Ic = current_sample["Irms_c"]

            t_sim = current_sample["time"]

            # -----------------------------
            # IGNORE INITIAL TRANSIENT
            # -----------------------------
            if t_sim < IGNORE_TIME:
                current_sample = {}
                return

            # -----------------------------
            # FEATURE ENGINEERING
            # -----------------------------
            v_unbalance = max(Va, Vb, Vc) - min(Va, Vb, Vc)
            i_unbalance = max(Ia, Ib, Ic) - min(Ia, Ib, Ic)

            X = pd.DataFrame([[
                Va, Vb, Vc,
                Ia, Ib, Ic,
                v_unbalance,
                i_unbalance
            ]], columns=[
                "Vrms_a", "Vrms_b", "Vrms_c",
                "Irms_a", "Irms_b", "Irms_c",
                "v_unbalance", "i_unbalance"
            ])

            # -----------------------------
            # PREDICTION
            # -----------------------------
            pred = model.predict(X)[0]
            prob = model.predict_proba(X).max()

            prediction_buffer.append(pred)

            # -----------------------------
            # STABILITY FILTER
            # -----------------------------
            if len(prediction_buffer) == STABILITY_COUNT and len(set(prediction_buffer)) == 1:
                final_pred = prediction_buffer[-1]

                current_time = time.strftime("%H:%M:%S")

                print(f"[{current_time}] {label_map[final_pred]} | SimTime: {round(t_sim,3)} | Prob: {round(prob,2)}")

            current_sample = {}

    except Exception as e:
        print("Error:", e)

# -----------------------------
# 4. RUN MQTT
# -----------------------------
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)
client.loop_forever()