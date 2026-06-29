import paho.mqtt.client as mqtt
import struct
import pandas as pd
import joblib
import time
from collections import deque

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --------------------------------------------------
# 1. LOAD MODEL
# --------------------------------------------------
model_path = "C:/Users/Admin/OneDrive/Desktop/P1/fault_model_multiclass.pkl"
model = joblib.load(model_path)

print("Model loaded")

# --------------------------------------------------
# 2. SETTINGS
# --------------------------------------------------
IGNORE_TIME = 0.2
STABILITY_COUNT = 5
MAX_POINTS = 200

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

# --------------------------------------------------
# 3. GRAPH DATA BUFFERS
# --------------------------------------------------
time_hist = deque(maxlen=MAX_POINTS)

Va_hist = deque(maxlen=MAX_POINTS)
Vb_hist = deque(maxlen=MAX_POINTS)
Vc_hist = deque(maxlen=MAX_POINTS)

Ia_hist = deque(maxlen=MAX_POINTS)
Ib_hist = deque(maxlen=MAX_POINTS)
Ic_hist = deque(maxlen=MAX_POINTS)

latest_fault = "WAITING..."
latest_prob = 0.0

# --------------------------------------------------
# 4. MQTT CALLBACKS
# --------------------------------------------------
def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected to MQTT")
    client.subscribe("rtds/#")

def on_message(client, userdata, msg):

    global current_sample
    global latest_fault
    global latest_prob

    try:

        value = struct.unpack("<d", msg.payload)[0]
        topic = msg.topic.split("/")[-1]

        current_sample[topic] = value

        required_topics = [
            "Vrms_a", "Vrms_b", "Vrms_c",
            "Irms_a", "Irms_b", "Irms_c",
            "time"
        ]

        if all(k in current_sample for k in required_topics):

            Va = current_sample["Vrms_a"]
            Vb = current_sample["Vrms_b"]
            Vc = current_sample["Vrms_c"]

            Ia = current_sample["Irms_a"]
            Ib = current_sample["Irms_b"]
            Ic = current_sample["Irms_c"]

            t_sim = current_sample["time"]

            # --------------------------------------
            # Ignore startup transient
            # --------------------------------------
            if t_sim < IGNORE_TIME:
                current_sample = {}
                return

            # --------------------------------------
            # Save for graph
            # --------------------------------------
            time_hist.append(t_sim)

            Va_hist.append(Va)
            Vb_hist.append(Vb)
            Vc_hist.append(Vc)

            Ia_hist.append(Ia)
            Ib_hist.append(Ib)
            Ic_hist.append(Ic)

            # --------------------------------------
            # Feature Engineering
            # --------------------------------------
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

            # --------------------------------------
            # Prediction
            # --------------------------------------
            pred = model.predict(X)[0]
            prob = model.predict_proba(X).max()

            prediction_buffer.append(pred)

            if (
                len(prediction_buffer) == STABILITY_COUNT
                and len(set(prediction_buffer)) == 1
            ):

                final_pred = prediction_buffer[-1]

                latest_fault = label_map[final_pred]
                latest_prob = round(prob * 100, 2)

                current_time = time.strftime("%H:%M:%S")

                print(
                    f"[{current_time}] "
                    f"{latest_fault} | "
                    f"SimTime: {round(t_sim,3)} | "
                    f"Prob: {latest_prob}%"
                )

            current_sample = {}

    except Exception as e:
        print("Error:", e)

# --------------------------------------------------
# 5. START MQTT
# --------------------------------------------------
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)

client.loop_start()

# --------------------------------------------------
# 6. MATPLOTLIB LIVE DASHBOARD
# --------------------------------------------------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

def update(frame):

    ax1.clear()
    ax2.clear()

    # -----------------------------
    # Voltage Plot
    # -----------------------------
    ax1.plot(list(time_hist), list(Va_hist), label="Vrms_A")
    ax1.plot(list(time_hist), list(Vb_hist), label="Vrms_B")
    ax1.plot(list(time_hist), list(Vc_hist), label="Vrms_C")

    ax1.set_title(
        f"Fault: {latest_fault} | Confidence: {latest_prob}%"
    )

    ax1.set_ylabel("Voltage RMS")
    ax1.grid(True)
    ax1.legend()

    # -----------------------------
    # Current Plot
    # -----------------------------
    ax2.plot(list(time_hist), list(Ia_hist), label="Irms_A")
    ax2.plot(list(time_hist), list(Ib_hist), label="Irms_B")
    ax2.plot(list(time_hist), list(Ic_hist), label="Irms_C")

    ax2.set_xlabel("Simulation Time (s)")
    ax2.set_ylabel("Current RMS")

    ax2.grid(True)
    ax2.legend()

plt.tight_layout()

ani = FuncAnimation(
    fig,
    update,
    interval=200,
    cache_frame_data=False
)

plt.show()

client.loop_stop()
client.disconnect()