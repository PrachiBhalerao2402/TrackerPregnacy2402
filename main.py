# import streamlit as st
# import google.generativeai as genai
# import json
# import pandas as pd
# from database import register_user, verify_user, save_full_report, get_user_history

# # --- CONFIGURATION ---
# # Replace with your actual Gemini API Key
# genai.configure(api_key="AIzaSyAR_U-wxIgEltMX0kZtBY9bc89SGVIIxt4")
# model = genai.GenerativeModel('gemini-2.5-flash')

# st.set_page_config(page_title="Maternal Health AI", layout="wide", page_icon="🤰")

# # --- INITIALIZE SESSION STATE ---
# if "authenticated" not in st.session_state:
#     st.session_state.authenticated = False
# if "user" not in st.session_state:
#     st.session_state.user = None
# if "page" not in st.session_state:
#     st.session_state.page = "Login"
# if "messages" not in st.session_state:
#     st.session_state.messages = [] # For Chat History

# # --- AUTHENTICATION FLOW ---
# def auth_flow():
#     if st.session_state.page == "Login":
#         st.title("🔐 Patient Login")
#         with st.container(border=True):
#             u = st.text_input("Username")
#             p = st.text_input("Password", type="password")
#             if st.button("Login", use_container_width=True):
#                 if verify_user(u, p):
#                     st.session_state.authenticated = True
#                     st.session_state.user = u
#                     st.rerun()
#                 else:
#                     st.error("Invalid credentials.")
#             if st.button("New user? Register here"):
#                 st.session_state.page = "Register"
#                 st.rerun()
#     else:
#         st.title("📝 Register New Account")
#         with st.container(border=True):
#             new_u = st.text_input("Choose Username")
#             new_e = st.text_input("Email")
#             new_p = st.text_input("Password", type="password")
#             if st.button("Create Account", use_container_width=True):
#                 success, msg = register_user(new_u, new_p, new_e)
#                 if success:
#                     st.success(msg)
#                     st.session_state.page = "Login"
#                     st.rerun()
#                 else:
#                     st.error(msg)
#             if st.button("Back to Login"):
#                 st.session_state.page = "Login"
#                 st.rerun()

# # --- MAIN DASHBOARD ---
# def show_full_dashboard():
#     st.sidebar.title(f"Welcome, {st.session_state.user}!")
#     if st.sidebar.button("Log Out"):
#         st.session_state.authenticated = False
#         st.session_state.user = None
#         st.rerun()
    
#     tab1, tab2, tab3 = st.tabs(["New Analysis", "Health History", "💬 AI Assistant"])

#     with tab1:
#         st.header("🤰 Pregnancy Health Risk Verifier")
        
#         with st.form("comprehensive_vitals_form"):
#             col1, col2, col3 = st.columns(3)
#             with col1:
#                 age = st.number_input("Age", 15, 55, 28)
#                 bp = st.text_input("Blood Pressure (mmHg)", "120/80")
#                 sugar = st.number_input("Blood Sugar (mg/dL)", 90)
#                 temp = st.number_input("Body Temperature (°F)", 98.6)
#                 hr = st.number_input("Heart Rate (bpm)", 75)
            
#             with col2:
#                 hb = st.number_input("Hemoglobin (g/dL)", 12.5)
#                 urine = st.number_input("Urine Protein (mg/dL)", 0)
#                 weight = st.number_input("Weight (kg)", 70.0)
#                 height = st.number_input("Height (cm)", 165.0)
#                 stress = st.slider("Stress Level", 1, 10, 5)

#             with col3:
#                 gravida = st.number_input("Gravida (Total Pregnancies)", 1)
#                 para = st.number_input("Para (Total Births)", 0)
#                 complications = st.selectbox("Previous Complications", ["None", "Miscarriage", "C-Section", "Preeclampsia", "Gestational Diabetes", "Multiple"])
#                 activity = st.selectbox("Activity Level", ["Sedentary", "Light", "Moderate", "Active"])
#                 edema = st.radio("Edema (Swelling)?", ["No", "Yes"])
#                 history = st.radio("Smoking/Alcohol History?", ["No", "Yes"])
                
#             submit = st.form_submit_button("Generate AI Visual Report")

#         if submit:
#             bmi = round(weight / ((height/100)**2), 2)
#             # Fetch last record for trend context
#             past = get_user_history(st.session_state.user)
#             last_val = past[0]['vitals']['bp'] if past else "N/A"

#             with st.spinner("AI is calculating risks and comparing trends..."):
#                 prompt = f"""
#                 Act as a Clinical Obstetrician. Use ACOG standards. 
#                 Data: Age {age}, BP {bp}, Sugar {sugar}, Hb {hb}, Protein {urine}, BMI {bmi}, Edema {edema}, History {complications}, Stress {stress}/10.
#                 Previous BP context: {last_val}.
                
#                 Return ONLY JSON: {{
#                     "risk_level": "Low/Med/High", "color": "green/orange/red",
#                     "summary": "Short clinical insight", "score": 0-100,
#                     "flags": ["list red flags if any"],
#                     "metrics": {{ "Vitals": 8, "History": 4, "Lifestyle": 6 }}
#                 }}
#                 """
#                 response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
#                 res = json.loads(response.text)
                
#                 # Save Data
#                 vitals_payload = {"bp": bp, "sugar": sugar, "hb": hb, "bmi": bmi, "weight": weight, "urine": urine}
#                 save_full_report(st.session_state.user, vitals_payload, res)
                
#                 # Visual Dashboard rendering
#                 st.divider()
#                 st.subheader(f"Status: :{res['color']}[{res['risk_level']} Risk]")
                
#                 c1, c2, c3 = st.columns([1, 1, 1])
#                 with c1:
#                     st.metric("Overall Safety Score", f"{res['score']}%")
#                     st.write("### 🚩 Key Observations")
#                     for flag in res['flags'] if res['flags'] else ["No red flags detected."]:
#                         st.info(flag)
                
#                 with c2:
#                     st.write("### 📊 Risk Distribution")
#                     st.bar_chart(pd.Series(res['metrics']))
                
#                 with c3:
#                     st.write("### 💡 AI Guidance")
#                     st.success(res['summary'])

#     with tab2:
#         st.header("📈 Health Journey History")
#         history = get_user_history(st.session_state.user)
#         if history:
#             df_hist = pd.DataFrame([{
#                 "Date": r['timestamp'].strftime("%Y-%m-%d %H:%M"), 
#                 "Blood Sugar": r['vitals']['sugar'], 
#                 "BMI": r['vitals']['bmi'],
#                 "Weight": r['vitals']['weight']
#             } for r in history])
#             st.line_chart(df_hist.set_index("Date")[["Blood Sugar", "Weight"]])
#             st.dataframe(df_hist, use_container_width=True)
#         else:
#             st.info("No reports found yet.")
    
#     with tab3:
#         st.header("🤰 Pregnancy Support Chatbot")
#         st.info("Ask me anything about your reports or pregnancy symptoms. (Non-Emergency Use Only)")

#         # Display Chat History
#         for message in st.session_state.messages:
#             with st.chat_message(message["role"]):
#                 st.markdown(message["content"])

#         # Chat Input
#         if prompt := st.chat_input("How can I help you today?"):
#             # Add user message to chat history
#             st.session_state.messages.append({"role": "user", "content": prompt})
#             with st.chat_message("user"):
#                 st.markdown(prompt)

#             # Generate AI Response
#             with st.chat_message("assistant"):
#                 # Fetch latest report to give the chatbot context
#                 history = get_user_history(st.session_state.user)
#                 latest_context = history[0] if history else "No data available."
                
#                 full_prompt = f"""
#                 You are a supportive, expert Pregnancy Assistant. 
#                 User Data: {latest_context}
#                 User Question: {prompt}
                
#                 Provide a clear, empathetic response based on ACOG standards. 
#                 Always include a reminder to consult a doctor for clinical concerns.
#                 """
                
#                 response = model.generate_content(full_prompt)
#                 st.markdown(response.text)
#                 st.session_state.messages.append({"role": "assistant", "content": response.text})

# # --- ROUTING ---
# if not st.session_state.authenticated:
#     auth_flow()
# else:
#     show_full_dashboard()

import streamlit as st
import datetime
from database import verify_user, register_user

st.set_page_config(page_title="Maternal AI", page_icon="🤰", layout="wide")

# Custom CSS for better styling
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { width: 100%; border-radius: 20px; height: 3em; background-color: #ff4b4b; color: white; }
    .card {
        padding: 20px;
        border-radius: 15px;
        background-color: white;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
        text-align: center;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    # --- LOGIN / REGISTER UI ---
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("https://cdn-icons-png.flaticon.com/512/3663/3663858.png", width=100)
        st.title("Maternal AI Companion")
        tab1, tab2 = st.tabs(["Secure Login", "Join our Community"])
        
        with tab1:
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.button("Sign In"):
                user = verify_user(u, p)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = u
                    st.session_state.due_date = user.get('due_date')
                    st.rerun()
                else: st.error("Invalid credentials")

        with tab2:
            new_u = st.text_input("Choose Username")
            new_p = st.text_input("Password", type="password", key="reg_p")
            new_d = st.date_input("Expected Due Date", datetime.date.today() + datetime.timedelta(weeks=30))
            if st.button("Register Now"):
                success, msg = register_user(new_u, new_p, "user@example.com", new_d)
                if success: st.success(msg)
                else: st.error(msg)
else:
    # --- ATTRACTIVE HOME PAGE ---
    st.title(f"🌸 Welcome back, {st.session_state.user}!")
    
    # Hero Section
    col_a, col_b = st.columns([2, 1])
    with col_a:
        st.markdown(f"""
        ### Your Journey Matters
        You are doing an amazing job! Regular checkups and tracking your vitals 
        ensure a healthy and safe pregnancy for both you and your baby.
        """)
        st.info("👈 Use the **Sidebar** to access your specialized health tools.")
    
    with col_b:
        # Quick Pregnancy Counter
        due = datetime.datetime.strptime(st.session_state.due_date, "%Y-%m-%d")
        days_left = (due - datetime.datetime.now()).days
        st.metric("Days until Big Day", f"{days_left} Days")

    st.divider()

    # Feature Cards Layout
    st.subheader("Your Care Suite")
    c1, c2, c3, c4 = st.columns(4)
    
    with c1:
        st.markdown('<div class="card">📈<br><b>Health Dashboard</b><br><small>Analyze vitals</small></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card">🥗<br><b>Food Safety</b><br><small>Scan ingredients</small></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="card">⏱️<br><b>Labor Timer</b><br><small>Track contractions</small></div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="card">💬<br><b>AI Assistant</b><br><small>Ask questions</small></div>', unsafe_allow_html=True)

    st.divider()
    
    if st.sidebar.button("Log Out"):
        st.session_state.authenticated = False
        st.rerun()