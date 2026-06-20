# import streamlit as st
# import pandas as pd
# import datetime
# from database import save_log, logs_col

# if not st.session_state.get("authenticated"):
#     st.warning("Please login on the Home page.")
#     st.stop()

# st.title("⏱️ Active Labor Monitor")
# st.markdown("""
#     This tool helps you track contractions to identify **Active Labor**. 
#     Medical professionals use the **5-1-1 Rule** to decide when it's time to head to the hospital.
# """)

# # --- THE 5-1-1 EXPLAINER ---
# with st.expander("📚 What is the 5-1-1 Rule?", expanded=False):
#     st.write("""
#     - **5 Minutes Apart:** Contractions occur every 5 minutes (from start to start).
#     - **1 Minute Long:** Each contraction lasts for at least 60 seconds.
#     - **1 Hour Steady:** This pattern stays consistent for one full hour.
#     """)

# # --- INTERACTIVE TIMER ---
# st.divider()
# col1, col2 = st.columns(2)

# with col1:
#     if st.button("🔥 START CONTRACTION", use_container_width=True):
#         save_log(st.session_state.user, "contraction_start", {"time": datetime.datetime.now()})
#         st.toast("Recording start time...")

# with col2:
#     if st.button("🛑 STOP CONTRACTION", use_container_width=True):
#         save_log(st.session_state.user, "contraction_stop", {"time": datetime.datetime.now()})
#         st.toast("Recording duration...")

# # --- DATA ANALYSIS ---
# st.subheader("📊 Recent Contraction History")

# # Fetch last 10 logs for this user
# raw_logs = list(logs_col.find({
#     "username": st.session_state.user, 
#     "type": {"$in": ["contraction_start", "contraction_stop"]}
# }).sort("timestamp", -1).limit(20))

# if len(raw_logs) > 1:
#     # Process logs into a readable table
#     data = []
#     # We iterate and match starts with stops
#     for i in range(len(raw_logs)-1):
#         if raw_logs[i]['type'] == "contraction_stop" and raw_logs[i+1]['type'] == "contraction_start":
#             duration = (raw_logs[i]['timestamp'] - raw_logs[i+1]['timestamp']).seconds
#             start_time = raw_logs[i+1]['timestamp']
            
#             # Calculate Frequency (time between this start and the previous start)
#             frequency = "---"
#             if i + 3 < len(raw_logs):
#                 freq_delta = (raw_logs[i+1]['timestamp'] - raw_logs[i+3]['timestamp']).seconds / 60
#                 frequency = f"{round(freq_delta, 1)} mins"

#             data.append({
#                 "Time": start_time.strftime("%H:%M:%S"),
#                 "Duration": f"{duration} sec",
#                 "Frequency": frequency
#             })

#     df = pd.DataFrame(data)
#     st.table(df)

#     # --- ALERT LOGIC ---
#     if len(data) >= 3:
#         # Check if the last 3 contractions meet 5-1-1 (Simplified logic)
#         last_dur = int(data[0]['Duration'].split()[0])
#         last_freq = float(data[0]['Frequency'].split()[0]) if "mins" in data[0]['Frequency'] else 10
        
#         if last_dur >= 60 and last_freq <= 5:
#             st.error("🚨 **Pattern Detected:** Your contractions are becoming frequent and long. Please prepare your hospital bag and notify your doctor.")
#             st.link_button("📞 Call Emergency Contact", "tel:911")
#         else:
#             st.success("✅ **Status:** Early labor or Braxton Hicks. Keep resting and staying hydrated.")
# else:
#     st.info("No contractions logged yet. Use the buttons above when you feel a contraction start and end.")

import streamlit as st
import pandas as pd
import datetime
import matplotlib.pyplot as plt
from database import save_log, db

if not st.session_state.get("authenticated"):
    st.warning("Please login on the Home page.")
    st.stop()

st.title("⏱️ Active Labor Monitor")

# --- 5-1-1 RULE VISUAL GUIDE ---
st.markdown("""
### The 5-1-1 Rule
Go to the hospital when your contractions are:
- **5** minutes apart (Frequency)
- **1** minute long (Duration)
- For **1** hour (Consistency)
""")



# [Image of contraction frequency and duration chart]


st.divider()

# --- CONTROLS ---
col1, col2 = st.columns(2)
with col1:
    if st.button("🔥 START CONTRACTION", use_container_width=True):
        save_log(st.session_state.user, "contraction_start", {"timestamp": datetime.datetime.now()})
        st.rerun()

with col2:
    if st.button("🛑 STOP CONTRACTION", use_container_width=True):
        save_log(st.session_state.user, "contraction_stop", {"timestamp": datetime.datetime.now()})
        st.rerun()

# --- DATA PROCESSING ---
# Fetch logs from MongoDB
logs = list(db['daily_logs'].find({
    "username": st.session_state.user,
    "type": {"$in": ["contraction_start", "contraction_stop"]}
}).sort("timestamp", -1).limit(30))

if len(logs) > 2:
    processed_data = []
    
    # Logic to pair starts and stops and calculate frequency
    for i in range(len(logs)-1):
        if logs[i]['type'] == "contraction_stop" and logs[i+1]['type'] == "contraction_start":
            start_time = logs[i+1]['timestamp']
            end_time = logs[i]['timestamp']
            duration_sec = (end_time - start_time).seconds
            
            # Frequency: Current Start minus Previous Start
            frequency_min = None
            for j in range(i+2, len(logs)):
                if logs[j]['type'] == "contraction_start":
                    frequency_min = (start_time - logs[j]['timestamp']).seconds / 60
                    break
            
            processed_data.append({
                "Time": start_time.strftime("%H:%M"),
                "Duration (sec)": duration_sec,
                "Frequency (min)": frequency_min,
                "RawTime": start_time
            })

    df = pd.DataFrame(processed_data)

    # --- VISUAL TREND CHART ---
    if not df.empty and df['Frequency (min)'].notnull().any():
        st.subheader("📉 Frequency Trend")
        st.info("When the blue line drops toward the '5 minute' mark, labor is advancing.")
        
        fig, ax = plt.subplots(figsize=(10, 4))
        # Plotting frequency over time
        plot_df = df.dropna(subset=['Frequency (min)']).sort_values('RawTime')
        ax.plot(plot_df['Time'], plot_df['Frequency (min)'], marker='o', linestyle='-', color='#ff4b4b', linewidth=2)
        
        # Add a "Hospital Zone" line at 5 minutes
        ax.axhline(y=5, color='gray', linestyle='--', label='5-1-1 Threshold')
        
        ax.set_ylabel("Minutes Apart")
        ax.set_xlabel("Time of Day")
        ax.invert_yaxis() # Invert so "closer together" moves the line UP visually
        ax.legend()
        st.pyplot(fig)

    # --- HISTORY TABLE ---
    # --- HISTORY TABLE ---
st.subheader("📋 Recent Logs")

# 1. Check if df exists and is not empty
if 'df' in locals() and not df.empty:
    # 2. Define the columns we want to show
    cols_to_show = ["Time", "Duration (sec)", "Frequency (min)"]
    
    # 3. Only show columns that actually exist in the dataframe
    available_cols = [c for c in cols_to_show if c in df.columns]
    
    if available_cols:
        st.table(df[available_cols].head(10))
    else:
        st.warning("No valid contraction pairs found yet.")
else:
    st.info("No full contraction pairs recorded. Make sure to press START and then STOP.")


# [Image of the stages of labor]