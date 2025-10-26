# 1. Import Modules
import streamlit as st
from parser import parse_resume

# 2. Set Page Title
st.title("📄 Smart Resume Parser")

# 3. File Upload
uploaded_file = st.file_uploader("Upload your Resume (PDF or DOCX)", type=["pdf", "docx"])

# 4. Process Uploaded File
if uploaded_file is not None:
    with open("temp_resume." + uploaded_file.name.split(".")[-1], "wb") as f:
        f.write(uploaded_file.read())
    result = parse_resume(f.name)
    
    # 5. Display Extracted Information
    st.subheader("Extracted Information")
    st.json(result)
else:
    st.info("Please upload a resume to extract information.")
