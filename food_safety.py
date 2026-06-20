import streamlit as st
import google.generativeai as genai
from PIL import Image

st.title("Food Safety Scanner")
img_file = st.file_uploader("Upload food image or label", type=['jpg', 'png', 'jpeg'])

if img_file:
    img = Image.open(img_file)
    st.image(img, width=300)
    model = genai.GenerativeModel('gemini-2.5-flash')
    with st.spinner("Analyzing..."):
        resp = model.generate_content(["Is this food safe for pregnancy? Check for listeria or mercury risks.", img])
        st.write(resp.text)