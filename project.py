import streamlit as st
import requests
from pathlib import Path
import PyPDF2

st.title("AI Audiobook Generator 🎧")

# -------------------- INPUT SECTION --------------------
# Text input
user_text = st.text_area("Enter your text here:")

# Document upload
uploaded_file = st.file_uploader("Or upload a document (TXT, PDF)", type=["txt", "pdf"])
if uploaded_file is not None:
    if uploaded_file.type == "text/plain":
        user_text = uploaded_file.read().decode("utf-8")
    elif uploaded_file.type == "application/pdf":
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        user_text = ""
        for page in pdf_reader.pages:
            user_text += page.extract_text()

# -------------------- OPTIONS --------------------
voice = st.selectbox("Choose a voice:", ["Male", "Female", "Narrator"])  # For future enhancement
tone = st.selectbox("Choose a tone:", ["Normal", "Funny", "Mysterious", "Serious"])  # For future enhancement

# -------------------- AUDIOBOOK GENERATION FUNCTION --------------------
def generate_audio(text):
    API_URL = "https://api-inference.huggingface.co/models/espnet/kan-bayashi_ljspeech_vits"
    headers = {"Authorization": f"Bearer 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"}  

    # Send text input (tone and voice are not supported by this model)
    response = requests.post(API_URL, headers=headers, json={"inputs": text})

    if response.status_code == 200:
        # Save OGG audio directly (no conversion)
        ogg_path = Path("output.ogg")
        with open(ogg_path, "wb") as f:
            f.write(response.content)
        return str(ogg_path)
    else:
        st.error(f"Audio generation failed: {response.status_code}, {response.text}")
        return None

# -------------------- GENERATE AUDIOBOOK BUTTON --------------------
if st.button("Generate Audiobook"):
    if user_text.strip():
        st.info("Generating audiobook... Please wait ⏳")
        audio_file = generate_audio(user_text)
        if audio_file:
            st.success("✅ Audiobook generated successfully!")
            st.audio(audio_file, format="audio/ogg")  # Play OGG directly
            st.download_button("Download Audiobook", open(audio_file, "rb"), file_name="audiobook.ogg")
    else:
        st.warning("Please enter some text or upload a document.")

# -------------------- TEXT REWRITE FUNCTION --------------------
def rewrite_text(text):
    API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-base"
    headers = {"Authorization": f"Bearer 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"} 
    payload = {"inputs": f"Rewrite the following text in a better style:\n{text}"}

    response = requests.post(API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json()[0]["generated_text"]
    else:
        return "⚠️ Rewrite failed. Please check your API key or model."

# -------------------- REWRITE TEXT BUTTON --------------------
if st.button("Rewrite Text with AI"):
    if user_text.strip():
        st.info("Rewriting text... Please wait ⏳")
        rewritten = rewrite_text(user_text)
        st.subheader("Rewritten Text")
        st.write(rewritten)
    else:
        st.warning("Please enter some text or upload a document.")

