import paho.mqtt.client as mqtt
import struct
import pandas as pd
import os

# -----------------------------
# 1. SETTINGS
# -----------------------------
MAX_SAMPLES = 2000   # per run

# Nominal values (adjust!)
V_NOM = 231
I_NOM = 18

# Thresholds (tune carefully)
V_TH = 2
I_TH = 100

# File path
save_path = "C:/Users/Admin/OneDrive/Desktop/P1/final_dataset.csv"

data_buffer = []        # stores all completed samples
current_sample = {}     # temporarily holds incoming values until one full sample is ready

# -----------------------------
# 2. MQTT CALLBACKS
# -----------------------------
def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected to MQTT broker")
    client.subscribe("rtds/#")     # Receive ALL topics starting with rtds/
    
def on_message(client, userdata, msg):
    global current_sample, data_buffer

    try:
        value = struct.unpack("<d", msg.payload)[0]
        topic = msg.topic.split("/")[-1]             # So topic becomes key

        current_sample[topic] = value                # Store partial data

        # Wait for full sample
        if all(k in current_sample for k in [        # Checks if ALL required signals arrived
            "Vrms_a", "Vrms_b", "Vrms_c",
            "Irms_a", "Irms_b", "Irms_c",
            "time"
        ]):

            Va = current_sample["Vrms_a"]            # Assign values to variables for easier use
            Vb = current_sample["Vrms_b"]
            Vc = current_sample["Vrms_c"]

            Ia = current_sample["Irms_a"]
            Ib = current_sample["Irms_b"]
            Ic = current_sample["Irms_c"]

            # -----------------------------
            # Phase-wise deviation
            # -----------------------------
            v_dev_a = abs(Va - V_NOM)
            v_dev_b = abs(Vb - V_NOM)
            v_dev_c = abs(Vc - V_NOM)

            i_dev_a = abs(Ia - I_NOM)
            i_dev_b = abs(Ib - I_NOM)
            i_dev_c = abs(Ic - I_NOM)

            # Phase flags
            A_fault = v_dev_a > V_TH or i_dev_a > I_TH
            B_fault = v_dev_b > V_TH or i_dev_b > I_TH
            C_fault = v_dev_c > V_TH or i_dev_c > I_TH

            # -----------------------------
            # Fault Classification
            # -----------------------------
            fault = 0  # Normal

            if A_fault and not B_fault and not C_fault:
                fault = 1   # A-G
            elif B_fault and not A_fault and not C_fault:
                fault = 2   # B-G
            elif C_fault and not A_fault and not B_fault:
                fault = 3   # C-G
            elif A_fault and B_fault and not C_fault:
                fault = 4   # A-B
            elif B_fault and C_fault and not A_fault:
                fault = 5   # B-C
            elif C_fault and A_fault and not B_fault:
                fault = 6   # C-A
            elif A_fault and B_fault and C_fault:
                fault = 7   # 3-phase

            # -----------------------------
            # Store data
            # -----------------------------
            data_buffer.append({                   # One row added
                "Vrms_a": Va,
                "Vrms_b": Vb,
                "Vrms_c": Vc,
                "Irms_a": Ia,
                "Irms_b": Ib,
                "Irms_c": Ic,
                "label": fault
            })

            print(f"Samples: {len(data_buffer)} | Label: {fault}")

            current_sample = {}                    # clears temporary buffer,prepares for next sample

            # Stop condition
            if len(data_buffer) >= MAX_SAMPLES:
                print("Run complete. Saving...")
                client.disconnect()

    except Exception as e:
        print("Error:", e)

# -----------------------------
# 3. RUN MQTT
# -----------------------------
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)
client.loop_forever()                                 # Start infinite listening loop

# -----------------------------
# 4. AUTO MERGE DATASET
# -----------------------------
df_new = pd.DataFrame(data_buffer)

if os.path.exists(save_path):
    df_old = pd.read_csv(save_path)
    df_final = pd.concat([df_old, df_new], ignore_index=True)
else:
    df_final = df_new

os.makedirs(os.path.dirname(save_path), exist_ok=True)
df_final.to_csv(save_path, index=False)

print("\nData saved to:", save_path)
print("Total samples:", len(df_final))