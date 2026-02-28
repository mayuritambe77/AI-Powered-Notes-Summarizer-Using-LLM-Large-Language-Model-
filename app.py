import streamlit as st
import requests
import os
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from docx import Document

# -----------------------------
# Load API Key
# -----------------------------
load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")

API_URL = "https://openrouter.ai/api/v1/chat/completions"

# -----------------------------
# Extract PDF Text
# -----------------------------
def extract_text_from_pdf(uploaded_file):
    text = ""
    reader = PdfReader(uploaded_file)

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text

# -----------------------------
# Extract DOCX Text
# -----------------------------
def extract_text_from_docx(uploaded_file):
    doc = Document(uploaded_file)
    text = ""

    for para in doc.paragraphs:
        text += para.text + "\n"

    return text

# -----------------------------
# Summarization Function
# -----------------------------
def summarize_notes(notes_text):

    response = requests.post(
        url=API_URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": "openrouter/free",
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert academic assistant that creates concise, structured revision notes."
                },
                {
                    "role": "user",
                    "content": f"Summarize the following notes into short bullet points for quick revision:\n\n{notes_text}"
                }
            ],
            "temperature": 0.5,
            "max_tokens": 800
        }
    )

    result = response.json()

    if "choices" not in result:
        return f"Error: {result}"

    return result["choices"][0]["message"]["content"]

# -----------------------------
# Streamlit UI
# -----------------------------

st.set_page_config(page_title="AI Notes Summarizer", page_icon="📚")

st.title("📚 AI Notes Summarizer")
st.write("Upload your notes or paste text to generate quick revision summaries.")

input_method = st.radio("Choose Input Method:", ["Paste Text", "Upload PDF", "Upload DOCX"])

notes_text = ""

if input_method == "Paste Text":
    notes_text = st.text_area("Paste your notes here:", height=300)

elif input_method == "Upload PDF":
    uploaded_file = st.file_uploader("Upload PDF file", type=["pdf"])
    if uploaded_file:
        notes_text = extract_text_from_pdf(uploaded_file)

elif input_method == "Upload DOCX":
    uploaded_file = st.file_uploader("Upload DOCX file", type=["docx"])
    if uploaded_file:
        notes_text = extract_text_from_docx(uploaded_file)

if st.button("Generate Summary 🚀"):

    if not notes_text.strip():
        st.warning("Please provide notes first.")
    else:
        with st.spinner("Generating summary..."):
            summary = summarize_notes(notes_text)

        st.subheader("📌 Quick Revision Summary")
        st.write(summary)
