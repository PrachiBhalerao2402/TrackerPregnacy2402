import streamlit as st
import google.generativeai as genai

# 1. Configuration
genai.configure(api_key="AIzaSyAR_U-wxIgEltMX0kZtBY9bc89SGVIIxt4")
model = genai.GenerativeModel('gemini-2.5-flash')

st.set_page_config(page_title="Maternal Health Tracker", layout="wide")

# 2. User Interface: Data Entry Form
st.title("🤰 Pregnancy Health Risk Verifier")
st.info("Enter the patient's current vitals and history to generate a clinical summary.")

with st.form("health_form"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        age = st.number_input("Age", min_value=15, max_value=55, value=28)
        bp = st.text_input("Blood Pressure (mmHg)", placeholder="e.g., 120/80")
        sugar = st.number_input("Blood Sugar (mg/dL)", value=90)
        temp = st.number_input("Body Temperature (°F)", value=98.6)
        
    with col2:
        hr = st.number_input("Heart Rate (bpm)", value=75)
        hb = st.number_input("Hemoglobin Level (g/dL)", value=12.5)
        urine = st.number_input("Urine Protein (mg/dL)", value=0)
        weight = st.number_input("Weight (kg)", value=70.0)
        height = st.number_input("Height (cm)", value=165.0)

    with col3:
        gravida = st.number_input("Gravida (Pregnancies)", min_value=1, value=1)
        para = st.number_input("Para (Births)", min_value=0, value=0)
        complications = st.selectbox("Previous Complications", 
            ["None", "Miscarriage", "C-Section", "Preeclampsia", "Gestational Diabetes", "Multiple"])
        stress = st.slider("Stress Level", 1, 10, 5)
        activity = st.selectbox("Activity Level", ["Sedentary", "Light", "Moderate", "Active"])
        edema = st.radio("Edema (Swelling)?", ["No", "Yes"])
        history = st.radio("Smoking/Alcohol History?", ["No", "Yes"])

    submit = st.form_submit_button("Check Risk Level & Generate Report")

# 3. Processing with Gemini
if submit:
    with st.spinner("Analyzing clinical data..."):
        # Construct the structured prompt
        patient_data = f"""
        Analyze the following pregnancy health data:
        - Age: {age} | BMI: {round(weight/((height/100)**2), 2)}
        - BP: {bp} | Sugar: {sugar} mg/dL | Temp: {temp}F
        - Heart Rate: {hr} bpm | Hb: {hb} g/dL | Urine Protein: {urine} mg/dL
        - Gravida/Para: {gravida}/{para}
        - History: {complications} | Edema: {edema} | Substance History: {history}
        - Lifestyle: Stress {stress}/10, Activity: {activity}
        """

        prompt = f"""
        Step 1: Extract all numerical values from the input.
        Step 2: Compare each value to standard ACOG (American College of Obstetricians and Gynecologists) guidelines.
        Step 3: Check for interactions (e.g., does High BP + Edema + History of Preeclampsia = High Risk?).
        Step 4: Generate the final verification.

        Patient Data: {patient_data}
        """

        # response = model.generate_content(prompt)
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
            temperature=0.1,  # Lower temperature = more deterministic/accurate
            top_p=0.95,
            ))
        
        st.divider()
        st.markdown(response.text)