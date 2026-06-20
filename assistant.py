import streamlit as st
import google.generativeai as genai

st.title("Pregnancy Assistant Chat")
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for m in st.session_state.chat_history:
    with st.chat_message(m["role"]): st.markdown(m["content"])

if p := st.chat_input("Ask a question..."):
    st.session_state.chat_history.append({"role": "user", "content": p})
    with st.chat_message("user"): st.markdown(p)
    
    model = genai.GenerativeModel('gemini-2.5-flash')
    resp = model.generate_content(f"User is pregnant. Context-aware answer for: {p}")
    
    with st.chat_message("assistant"):
        st.markdown(resp.text)
    st.session_state.chat_history.append({"role": "assistant", "content": resp.text})