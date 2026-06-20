# import streamlit as st
# import google.generativeai as genai
# import json
# import pandas as pd
# import matplotlib.pyplot as plt
# from database import save_full_report, get_user_history

# if not st.session_state.get("authenticated"):
#     st.warning("Please login on the Home page first.")
#     st.stop()

# genai.configure(api_key="AIzaSyAR_U-wxIgEltMX0kZtBY9bc89SGVIIxt4")
# model = genai.GenerativeModel('gemini-2.5-flash')

# st.title("Health Analysis Dashboard")

# with st.form("vitals_form"):
#     c1, c2, c3 = st.columns(3)
#     with c1:
#         age = st.number_input("Age", 15, 55, 28)
#         bp = st.text_input("Blood Pressure", "120/80")
#         sugar = st.number_input("Blood Sugar", 90)
#         temp = st.number_input("Temp (F)", 98.6)
#     with c2:
#         hr = st.number_input("Heart Rate", 75)
#         hb = st.number_input("Hemoglobin", 12.5)
#         urine = st.number_input("Urine Protein", 0)
#         weight = st.number_input("Weight (kg)", 70.0)
#     with c3:
#         height = st.number_input("Height (cm)", 165.0)
#         gravida = st.number_input("Gravida", 1)
#         para = st.number_input("Para", 0)
#         edema = st.radio("Edema?", ["No", "Yes"])
    
#     submit = st.form_submit_button("Generate Clinical Report")

# if submit:
#     bmi = round(weight / ((height/100)**2), 2)
#     prompt = f"Analyze: BP {bp}, Sugar {sugar}, Hb {hb}, BMI {bmi}, Protein {urine}. Return JSON: {{'score': 0-100, 'risk_level': 'Low/High', 'color': 'green/red', 'summary': '...'}}"
    
#     res = json.loads(model.generate_content(prompt, generation_config={"response_mime_type":"application/json"}).text)
#     save_full_report(st.session_state.user, {"bp":bp, "bmi":bmi, "weight":weight, "sugar":sugar}, res)
    
#     st.markdown(f"<h1 style='color:{res['color']};'>{res['score']}% Health Score</h1>", unsafe_allow_html=True)
#     st.info(res['summary'])
    
#     history = get_user_history(st.session_state.user)
#     if len(history) > 1:
#         df = pd.DataFrame([{"Date": r['timestamp'].strftime("%d %b"), "BMI": r['vitals']['bmi']} for r in history]).iloc[::-1]
#         st.line_chart(df.set_index("Date"))



# import streamlit as st
# import google.generativeai as genai
# import json
# import pandas as pd
# import matplotlib.pyplot as plt
# from database import save_full_report, get_recent_vitals

# if not st.session_state.get("authenticated"):
#     st.warning("Please login on the Home page.")
#     st.stop()

# genai.configure(api_key="AIzaSyAR_U-wxIgEltMX0kZtBY9bc89SGVIIxt4")
# model = genai.GenerativeModel('gemini-2.5-flash')

# st.title("🩺 Interactive Health Dashboard")

# # --- INPUT FORM ---
# with st.form("vitals_form", clear_on_submit=False):
#     st.subheader("Current Checkup Data")
#     c1, c2, c3 = st.columns(3)
#     with c1:
#         age = st.number_input("Age", 15, 55, 28)
#         bp = st.text_input("Blood Pressure", "120/80")
#         sugar = st.number_input("Blood Sugar (mg/dL)", 90)
#     with c2:
#         hb = st.number_input("Hemoglobin (g/dL)", 12.5)
#         urine = st.number_input("Urine Protein", 0)
#         weight = st.number_input("Weight (kg)", 70.0)
#     with c3:
#         height = st.number_input("Height (cm)", 165.0)
#         temp = st.number_input("Temp (°F)", 98.6)
#         edema = st.radio("Severe Edema?", ["No", "Yes"])
    
#     submit = st.form_submit_button("Run Clinical Analysis")

# if submit:
#     bmi = round(weight / ((height/100)**2), 2)
    
#     # AI Prompt for Detailed JSON
#     prompt = f"""
#     Analyze Pregnancy Vitals: BP {bp}, Sugar {sugar}, Hb {hb}, BMI {bmi}, Protein {urine}, Edema {edema}.
#     Return JSON only: {{
#         "score": 0-100,
#         "risk": "Low/Medium/High",
#         "color": "green/orange/red",
#         "summary": "Detailed medical summary",
#         "alerts": ["Alert 1", "Alert 2"],
#         "advice": ["Action 1", "Action 2"]
#     }}
#     """
    
#     with st.spinner("AI analyzing trends..."):
#         res = json.loads(model.generate_content(prompt, generation_config={"response_mime_type":"application/json"}).text)
        
#         # Save to DB
#         current_vitals = {"bp": bp, "sugar": sugar, "hb": hb, "bmi": bmi, "weight": weight, "urine": urine, "edema": edema}
#         save_full_report(st.session_state.user, current_vitals, res)

#         # --- THE INTERACTIVE REPORT ---
#         st.divider()
        
#         # 1. Status Cards
#         col_score, col_risk = st.columns(2)
#         with col_score:
#             st.metric("Health Score", f"{res['score']}%", delta=None)
#             st.progress(res['score'] / 100)
#         with col_risk:
#             st.markdown(f"### Status: :{res['color']}[{res['risk']} Risk]")
#             if res['alerts']:
#                 for alert in res['alerts']:
#                     st.warning(f"⚠️ {alert}")

#         # 2. Detailed Summary
#         st.info(f"**AI Clinical Summary:** {res['summary']}")

#         # 3. Visual Trend Graph
#         st.subheader("📈 Historical Health Trends")
#         history = get_recent_vitals(st.session_state.user)
        
#         if len(history) > 1:
#             # Prepare data for plotting
#             hist_df = pd.DataFrame([{
#                 "Date": r['timestamp'].strftime("%d %b"),
#                 "BMI": r['vitals'].get('bmi', 0),
#                 "Weight": r['vitals'].get('weight', 0)
#             } for r in history]).iloc[::-1]

#             fig, ax1 = plt.subplots(figsize=(10, 4))
#             ax1.set_xlabel('Timeline')
#             ax1.set_ylabel('BMI', color='tab:blue')
#             ax1.plot(hist_df['Date'], hist_df['BMI'], color='tab:blue', marker='o', label='BMI')
#             ax1.tick_params(axis='y', labelcolor='tab:blue')

#             ax2 = ax1.twinx()
#             ax2.set_ylabel('Weight (kg)', color='tab:red')
#             ax2.plot(hist_df['Date'], hist_df['Weight'], color='tab:red', linestyle='--', marker='s', label='Weight')
#             ax2.tick_params(axis='y', labelcolor='tab:red')
            
#             fig.tight_layout()
#             st.pyplot(fig)
#         else:
#             st.write("Keep logging your data to see visual trends here!")

#         # 4. Actionable Advice
#         st.subheader("📋 Recommended Next Steps")
#         cols = st.columns(len(res['advice']))
#         for i, act in enumerate(res['advice']):
#             cols[i].success(act)
#Proper
import streamlit as st
import google.generativeai as genai
import json
import pandas as pd
import matplotlib.pyplot as plt
from database import save_full_report, get_recent_vitals

if not st.session_state.get("authenticated"):
    st.warning("Please login on the Home page.")
    st.stop()

genai.configure(api_key="AIzaSyAZ3CKZn24_3-g5jXx8DPWO7ue4PxyxcY8")
model = genai.GenerativeModel('gemini-2.5-flash')

st.title("🩺 Interactive Health Dashboard")

with st.form("vitals_form", clear_on_submit=False):
    st.markdown("### 1. Primary Physical Vitals")
    c1, c2, c3 = st.columns(3)
    with c1:
        age = st.number_input("Age", 15, 55, 28)
        bp = st.text_input("Blood Pressure (mmHg)", "120/80", help="Format: Systolic/Diastolic")
        temp = st.number_input("Body Temp (°F)", 97.0, 105.0, 98.6)
    with c2:
        weight = st.number_input("Current Weight (kg)", 30.0, 200.0, 70.0)
        height = st.number_input("Height (cm)", 100.0, 250.0, 165.0)
        pulse = st.number_input("Pulse Rate (bpm)", 40, 180, 80)
    with c3:
        weeks = st.number_input("Weeks of Gestation", 1, 42, 20)
        edema = st.radio("Edema (Swelling)", ["None", "Mild (+1)", "Moderate (+2)", "Severe (+3)"])
        fetal_hr = st.number_input("Fetal Heart Rate (bpm)", 0, 200, 140, help="Normal is 110-160")

    st.markdown("---")
    st.markdown("### 2. Blood & Urine Lab Markers")
    l1, l2, l3 = st.columns(3)
    with l1:
        sugar_f = st.number_input("Fasting Sugar (mg/dL)", 50, 300, 90)
        sugar_pp = st.number_input("Post-Prandial Sugar (mg/dL)", 50, 400, 120)
        hb = st.number_input("Hemoglobin (g/dL)", 5.0, 20.0, 12.0)
    with l2:
        platelets = st.number_input("Platelet Count (lakhs/mm³)", 0.5, 6.0, 2.5, step=0.1)
        blood_group = st.selectbox("Blood Group & Rh", ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"])
        rh_incompat = st.checkbox("History of Rh Incompatibility?")
    with l3:
        urine_protein = st.selectbox("Urine Protein (Albumin)", ["Nil", "Trace", "1+", "2+", "3+", "4+"])
        urine_sugar = st.selectbox("Urine Sugar", ["Nil", "Trace", "Present"])
        thyroid_tsh = st.number_input("TSH Level (mIU/L)", 0.0, 20.0, 2.5)

    submit = st.form_submit_button("🩺 Run Full Clinical Audit")

if submit:
    bmi = round(weight / ((height/100)**2), 2)
    
    # Detailed AI prompt including new clinical markers
    prompt = f"""
    Act as an OB-GYN specialist. Analyze these pregnancy test results:
    - Gestation: {weeks} weeks
    - BMI: {bmi}, BP: {bp}, Pulse: {pulse}, Temp: {temp}
    - Edema: {edema}, Fetal HR: {fetal_hr}
    - Sugar: Fasting {sugar_f}, PP {sugar_pp}
    - Blood: Hb {hb}, Platelets {platelets}, TSH {thyroid_tsh}
    - Urine: Protein {urine_protein}, Sugar {urine_sugar}
    
    Return JSON: {{
        "score": 0-100,
        "risk": "Low/Medium/High",
        "color": "green/orange/red",
        "clinical_summary": "Summary of markers",
        "priority_alerts": [],
        "medical_advice": [],
        "next_tests": ["List suggested follow-up tests"]
    }}
    """
    
    with st.spinner("Processing clinical data..."):
        res = json.loads(model.generate_content(prompt, generation_config={"response_mime_type":"application/json"}).text)
        
        # Save to DB
        vitals_payload = {
            "weeks": weeks, "bp": bp, "bmi": bmi, "weight": weight, 
            "sugar_f": sugar_f, "sugar_pp": sugar_pp, "hb": hb, 
            "platelets": platelets, "urine_protein": urine_protein, "fetal_hr": fetal_hr
        }
        save_full_report(st.session_state.user, vitals_payload, res)

        # UI RENDERING
        st.divider()
        c_score, c_risk = st.columns(2)
        c_score.metric("Health Score", f"{res['score']}%")
        c_risk.markdown(f"### Status: :{res['color']}[{res['risk']} Risk]")
        
        for alert in res['priority_alerts']:
            st.error(f"🚨 {alert}")
            
        st.info(f"**Clinical Summary:** {res['clinical_summary']}")

        # Trend Graph
        st.subheader("📊 Health Progress")
        history = get_recent_vitals(st.session_state.user)
        if len(history) > 1:
            h_df = pd.DataFrame([{
                "Week": r['vitals'].get('weeks', 0),
                "Weight": r['vitals'].get('weight', 0),
                "HB": r['vitals'].get('hb', 0)
            } for r in history]).sort_values("Week")
            
            st.line_chart(h_df.set_index("Week"))

        # Advice Section
        st.subheader("📋 Care Plan")
        a1, a2 = st.columns(2)
        with a1:
            st.write("**Doctor's Advice:**")
            for item in res['medical_advice']: st.write(f"- {item}")
        with a2:
            st.write("**Suggested Next Tests:**")
            for test in res['next_tests']: st.write(f"- {test}")

# import streamlit as st
# import google.generativeai as genai
# import json
# import pandas as pd
# import matplotlib.pyplot as plt
# from datetime import datetime
# from database import save_full_report, get_recent_vitals

# # --- PAGE CONFIG & AUTH ---
# if not st.session_state.get("authenticated"):
#     st.warning("Please login on the Home page.")
#     st.stop()

# # --- AI SETUP ---
# # Note: Ensure your API Key is kept secure in a .env file for production
# genai.configure(api_key="AIzaSyAR_U-wxIgEltMX0kZtBY9bc89SGVIIxt4")
# model = genai.GenerativeModel('gemini-2.0-flash') # Using stable flash model

# st.title("🩺 Interactive Health Dashboard")
# st.markdown("Enter your latest checkup details to generate an AI-powered clinical audit.")

# # --- INPUT FORM ---
# with st.form("vitals_form", clear_on_submit=False):
    
#     # SECTION 1: PHYSICAL VITALS
#     st.markdown("### 1. Primary Physical Vitals")
#     c1, c2, c3 = st.columns(3)
#     with c1:
#         age = st.number_input("Age", 15, 55, 28)
#         bp = st.text_input("Blood Pressure (mmHg)", "120/80", help="Format: Systolic/Diastolic")
#         temp = st.number_input("Body Temp (°F)", 97.0, 105.0, 98.6)
#     with c2:
#         weight = st.number_input("Current Weight (kg)", 30.0, 200.0, 70.0)
#         height = st.number_input("Height (cm)", 100.0, 250.0, 165.0)
#         pulse = st.number_input("Pulse Rate (bpm)", 40, 180, 80)
#     with c3:
#         weeks = st.number_input("Weeks of Gestation", 1, 42, 20)
#         fetal_hr = st.number_input("Fetal Heart Rate (bpm)", 0, 200, 140)
#         edema = st.radio("Edema (Swelling)", ["None", "Mild (+1)", "Moderate (+2)", "Severe (+3)"])

#     st.divider()

#     # SECTION 2: LAB MARKERS
#     st.markdown("### 2. Blood & Urine Lab Markers")
#     l1, l2, l3 = st.columns(3)
#     with l1:
#         sugar_f = st.number_input("Fasting Sugar (mg/dL)", 50, 300, 90)
#         sugar_pp = st.number_input("Post-Prandial Sugar (mg/dL)", 50, 400, 120)
#         hb = st.number_input("Hemoglobin (g/dL)", 5.0, 20.0, 12.0)
#     with l2:
#         platelets = st.number_input("Platelets (lakhs/mm³)", 0.5, 6.0, 2.5, step=0.1)
#         urine_protein = st.selectbox("Urine Protein", ["Nil", "Trace", "1+", "2+", "3+", "4+"])
#         thyroid_tsh = st.number_input("TSH Level (mIU/L)", 0.0, 20.0, 2.5)
#     with l3:
#         blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"])
#         urine_sugar = st.selectbox("Urine Sugar", ["Nil", "Trace", "Present"])
#         rh_incompat = st.checkbox("History of Rh Incompatibility?")

#     st.divider()

#     # SECTION 3: OBSTETRIC HISTORY & LIFESTYLE (The New Fields)
#     st.markdown("### 3. Obstetric History & Lifestyle")
#     h1, h2, h3 = st.columns(3)
#     with h1:
#         gravida = st.number_input("Gravida (Total Pregnancies)", 1, 15, 1)
#         para = st.number_input("Para (Total Births)", 0, 15, 0)
#     with h2:
#         complications = st.selectbox("Previous Complications", ["None", "Miscarriage", "C-Section", "Preeclampsia", "Gestational Diabetes", "Multiple"])
#         activity = st.selectbox("Activity Level", ["Sedentary", "Light", "Moderate", "Active"])
#     with h3:
#         lifestyle_hist = st.radio("Smoking/Alcohol History?", ["No", "Yes"])

#     submit = st.form_submit_button("🩺 Run Full Clinical Audit", use_container_width=True)

# # --- LOGIC & AI ANALYSIS ---
# if submit:
#     bmi = round(weight / ((height/100)**2), 2)
    
#     # Prompting the AI with the NEW fields
#     prompt = f"""
#     Act as an OB-GYN. Analyze these pregnancy results:
#     - Status: {weeks} weeks pregnant. Gravida: {gravida}, Para: {para}.
#     - Medical History: {complications} complications.
#     - Lifestyle: {activity} activity level. Smoking/Alcohol: {lifestyle_hist}.
#     - Vitals: BP {bp}, BMI {bmi}, Pulse {pulse}, Temp {temp}, Fetal HR {fetal_hr}.
#     - Labs: Fasting Sugar {sugar_f}, PP Sugar {sugar_pp}, Hb {hb}, Platelets {platelets}, Urine Protein {urine_protein}.
    
#     Return ONLY a JSON object:
#     {{
#         "score": 0-100,
#         "risk": "Low/Medium/High",
#         "color": "green/orange/red",
#         "clinical_summary": "Short summary",
#         "priority_alerts": ["list of urgent concerns"],
#         "medical_advice": ["steps to take"],
#         "next_tests": ["suggested follow-ups"]
#     }}
#     """
    
#     with st.spinner("AI is analyzing clinical markers..."):
#         try:
#             response = model.generate_content(prompt, generation_config={"response_mime_type":"application/json"})
#             res = json.loads(response.text)
            
#             # Prepare Payload for MongoDB
#             vitals_payload = {
#                 "weeks": weeks, "bp": bp, "bmi": bmi, "weight": weight, 
#                 "gravida": gravida, "para": para, "hb": hb, "fetal_hr": fetal_hr,
#                 "urine_protein": urine_protein, "complications": complications
#             }
            
#             # Save to Database
#             save_full_report(st.session_state.user, vitals_payload, res)

#             # --- UI RENDERING ---
#             st.divider()
#             col_score, col_risk = st.columns(2)
#             col_score.metric("Health Score", f"{res['score']}%")
#             col_risk.markdown(f"### Status: :{res['color']}[{res['risk']} Risk]")
            
#             for alert in res['priority_alerts']:
#                 st.error(f"🚨 {alert}")
                
#             st.info(f"**Clinical Summary:** {res['clinical_summary']}")

#             # History Trend
#             st.subheader("📈 Health Progress")
#             history = get_recent_vitals(st.session_state.user)
#             if len(history) > 1:
#                 h_df = pd.DataFrame([{
#                     "Week": r['vitals'].get('weeks', 0),
#                     "Weight": r['vitals'].get('weight', 0),
#                     "HB": r['vitals'].get('hb', 0)
#                 } for r in history]).sort_values("Week")
#                 st.line_chart(h_df.set_index("Week"))

#             # Advice Sections
#             a1, a2 = st.columns(2)
#             with a1:
#                 st.write("**Doctor's Advice:**")
#                 for item in res['medical_advice']: st.write(f"- {item}")
#             with a2:
#                 st.write("**Suggested Next Tests:**")
#                 for test in res['next_tests']: st.write(f"- {test}")
                
#         except Exception as e:
#             st.error(f"Error in AI Analysis: {e}")

# else:
#     st.light_blue_info = st.info("Fill out the form above to see your health trends and AI-generated advice.")

# import streamlit as st
# import google.generativeai as genai
# import json
# import pandas as pd
# import matplotlib.pyplot as plt
# from database import save_full_report, get_recent_vitals

# if not st.session_state.get("authenticated"):
#     st.warning("Please login on the Home page.")
#     st.stop()

# # genai.configure(api_key="AIzaSyAR_U-wxIgEltMX0kZtBY9bc89SGVIIxt4")
# genai.configure(api_key="AIzaSyAXqLQ3a3IDAhCqZI7sSgfrbYgbATEsuQo")
# model = genai.GenerativeModel('gemini-2.5-flash')

# st.title("🩺 Interactive Health Dashboard")

# with st.form("vitals_form", clear_on_submit=False):
#     st.markdown("### 1. Primary Physical Vitals")
#     c1, c2, c3 = st.columns(3)
#     with c1:
#         age = st.number_input("Age", 15, 55, 28)
#         bp = st.text_input("Blood Pressure (mmHg)", "120/80", help="Format: Systolic/Diastolic")
#         temp = st.number_input("Body Temp (°F)", 97.0, 105.0, 98.6)
#     with c2:
#         weight = st.number_input("Current Weight (kg)", 30.0, 200.0, 70.0)
#         height = st.number_input("Height (cm)", 100.0, 250.0, 165.0)
#         pulse = st.number_input("Pulse Rate (bpm)", 40, 180, 80)
#     with c3:
#         weeks = st.number_input("Weeks of Gestation", 1, 42, 20)
#         edema = st.radio("Edema (Swelling)", ["None", "Mild (+1)", "Moderate (+2)", "Severe (+3)"])
#         fetal_hr = st.number_input("Fetal Heart Rate (bpm)", 0, 200, 140, help="Normal is 110-160")

#     st.markdown("---")
#     st.markdown("### 2. Blood & Urine Lab Markers")
#     l1, l2, l3 = st.columns(3)
#     with l1:
#         sugar_f = st.number_input("Fasting Sugar (mg/dL)", 50, 300, 90)
#         sugar_pp = st.number_input("Post-Prandial Sugar (mg/dL)", 50, 400, 120)
#         hb = st.number_input("Hemoglobin (g/dL)", 5.0, 20.0, 12.0)
#     with l2:
#         platelets = st.number_input("Platelet Count (lakhs/mm³)", 0.5, 6.0, 2.5, step=0.1)
#         blood_group = st.selectbox("Blood Group & Rh", ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"])
#         rh_incompat = st.checkbox("History of Rh Incompatibility?")
#     with l3:
#         urine_protein = st.selectbox("Urine Protein (Albumin)", ["Nil", "Trace", "1+", "2+", "3+", "4+"])
#         urine_sugar = st.selectbox("Urine Sugar", ["Nil", "Trace", "Present"])
#         thyroid_tsh = st.number_input("TSH Level (mIU/L)", 0.0, 20.0, 2.5)

#     submit = st.form_submit_button("🩺 Run Full Clinical Audit")

# if submit:
#     bmi = round(weight / ((height/100)**2), 2)
#     prompt = f"""
#     Act as an OB-GYN specialist. 
#     Strict Rule: You must be mathematically consistent. Identical vitals must result 
#     in the exact same 'score' and 'accuracy_confidence' every time.
    
#     Data to Analyze:
#     - Gestation: {weeks} weeks
#     - BMI: {bmi}, BP: {bp}, Pulse: {pulse}, Temp: {temp}
#     - Edema: {edema}, Fetal HR: {fetal_hr}
#     - Sugar: Fasting {sugar_f}, PP {sugar_pp}
#     - Blood: Hb {hb}, Platelets {platelets}, TSH {thyroid_tsh}
#     - Urine: Protein {urine_protein}, Sugar {urine_sugar}
    
#     Return JSON: {{
#         "score": 0-100,
#         "accuracy_confidence": 0-100,
#         "risk": "Low/Medium/High",
#         "color": "green/orange/red",
#         "clinical_summary": "Summary of markers",
#         "priority_alerts": [],
#         "medical_advice": [],
#         "next_tests": []
#     }}
#     """
    
#     with st.spinner("Processing clinical data..."):
#         # Generate Content
#         response_raw = model.generate_content(prompt, generation_config={"response_mime_type":"application/json"}).text
#         res = json.loads(response_raw)
        
#         # Save to DB (Ensure the payload includes all markers for history)
#         vitals_payload = {
#             "weeks": weeks, "bp": bp, "bmi": bmi, "weight": weight, "age": age,
#             "sugar_f": sugar_f, "sugar_pp": sugar_pp, "hb": hb,
#             "platelets": platelets, "urine_protein": urine_protein,
#             "fetal_hr": fetal_hr, "edema": edema, "tsh": thyroid_tsh
#         }
#         save_full_report(st.session_state.user, vitals_payload, res)

#         # --- UI RENDERING UPGRADE ---
#         st.divider()
        
#         # Display Scores in a 3-column layout
#         m1, m2, m3 = st.columns(3)
        
#         with m1:
#             st.metric("Health Score", f"{res['score']}%", help="Overall health status of the pregnancy.")
        
#         with m2:
#             # This is your new Accuracy/Confidence Metric
#             acc = res.get('accuracy_confidence', 85) # Fallback to 85 if key missing
#             st.metric("Analysis Accuracy", f"{acc}%", help="AI confidence level based on data completeness.")
            
#         with m3:
#             st.markdown(f"### Status: :{res['color']}[{res['risk']} Risk]")
        
#         # Visual Progress for Accuracy
#         st.progress(acc/100, text=f"AI Confidence Level: {acc}%")

#         # Priority Alerts
#         if res['priority_alerts']:
#             for alert in res['priority_alerts']:
#                 st.error(f"🚨 {alert}")
#         else:
#             st.success("✅ No immediate priority alerts detected.")
        
#         for alert in res['priority_alerts']:
#             st.error(f"🚨 {alert}")
            
#         st.info(f"**Clinical Summary:** {res['clinical_summary']}")

#         # Trend Graph
#         st.subheader("📊 Health Progress")
#         history = get_recent_vitals(st.session_state.user)
#         if len(history) > 1:
#             h_df = pd.DataFrame([{
#                 "Week": r['vitals'].get('weeks', 0),
#                 "Weight": r['vitals'].get('weight', 0),
#                 "HB": r['vitals'].get('hb', 0)
#             } for r in history]).sort_values("Week")
            
#             st.line_chart(h_df.set_index("Week"))

#         # Advice Section
#         st.subheader("📋 Care Plan")
#         a1, a2 = st.columns(2)
#         with a1:
#             st.write("**Doctor's Advice:**")
#             for item in res['medical_advice']: st.write(f"- {item}")
#         with a2:
#             st.write("**Suggested Next Tests:**")
#             for test in res['next_tests']: st.write(f"- {test}")