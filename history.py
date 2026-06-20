import streamlit as st
import pandas as pd
from database import get_all_reports

st.set_page_config(page_title="Medical History", layout="wide")

if not st.session_state.get("authenticated"):
    st.warning("Please login on the Home page.")
    st.stop()

st.title("📜 Your Medical History")
st.write("View all your past AI checkups and health trends below.")

# Fetch data
reports = get_all_reports(st.session_state.user)

if not reports:
    st.info("No checkups recorded yet. Head over to the Dashboard to start your first analysis!")
else:
    # 1. Create a clean Summary Table
    summary_list = []
    for r in reports:
        summary_list.append({
            "Date": r['timestamp'].strftime("%Y-%m-%d %H:%M"),
            "Risk Level": r['ai_analysis'].get('risk_level', 'N/A'),
            "Health Score": f"{r['ai_analysis'].get('score', 0)}%",
            "BP": r['vitals'].get('bp', 'N/A'),
            "Weight": f"{r['vitals'].get('weight', 'N/A')} kg"
        })
    
    df = pd.DataFrame(summary_list)
    
    # Display the table with color coding
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()

    # 2. Detailed Report Look-up
    st.subheader("🔍 View Detailed Report")
    report_dates = [r['timestamp'].strftime("%Y-%m-%d %H:%M") for r in reports]
    selected_date = st.selectbox("Select a checkup date to view the full AI analysis:", report_dates)

    # Find the selected report object
    selected_report = next(r for r in reports if r['timestamp'].strftime("%Y-%m-%d %H:%M") == selected_date)

    # Display the full details in an "Expansion" box
    with st.expander(f"Full Report for {selected_date}", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🩺 Recorded Vitals")
            for key, val in selected_report['vitals'].items():
                st.write(f"**{key.upper()}:** {val}")
        
        with col2:
            risk_color = selected_report['ai_analysis'].get('color', 'blue')
            st.markdown(f"#### 🤖 AI Analysis")
            st.markdown(f"**Status:** :{risk_color}[{selected_report['ai_analysis'].get('risk_level', 'Unknown')}]")
            st.write(f"**Score:** {selected_report['ai_analysis'].get('score', 0)}%")
            st.info(selected_report['ai_analysis'].get('summary', 'No summary available.'))
            
            if 'recommendations' in selected_report['ai_analysis']:
                st.write("**Recommendations:**")
                for rec in selected_report['ai_analysis']['recommendations']:
                    st.write(f"- {rec}")