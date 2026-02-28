import requests
import os
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from docx import Document

# -------------------------------
# Load Environment Variables
# -------------------------------
load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise ValueError("❌ API key not found. Please set OPENROUTER_API_KEY in .env file.")

API_URL = "https://openrouter.ai/api/v1/chat/completions"


# -------------------------------
# Extract Text from PDF
# -------------------------------
def extract_text_from_pdf(file_path):
    try:
        text = ""
        reader = PdfReader(file_path)

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        return text

    except Exception as e:
        return f"❌ Error reading PDF: {str(e)}"


# -------------------------------
# Extract Text from DOCX
# -------------------------------
def extract_text_from_docx(file_path):
    try:
        doc = Document(file_path)
        text = ""

        for para in doc.paragraphs:
            text += para.text + "\n"

        return text

    except Exception as e:
        return f"❌ Error reading DOCX: {str(e)}"


# -------------------------------
# Summarize Notes Using OpenRouter
# -------------------------------
def summarize_notes(notes_text):
    try:
        response = requests.post(
            url=API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openrouter/free",  # Free model router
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

        if response.status_code != 200:
            return f"❌ HTTP Error {response.status_code}:\n{response.text}"

        result = response.json()

        if "choices" not in result:
            return f"❌ API Error:\n{result}"

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        return f"❌ Unexpected Error: {str(e)}"


# -------------------------------
# Main Program
# -------------------------------
if __name__ == "__main__":

    print("📚 AI Notes Summarizer")
    print("Choose input method:")
    print("1 - Paste text manually")
    print("2 - Upload PDF")
    print("3 - Upload DOCX")

    choice = input("Enter choice (1/2/3): ")

    notes = ""

    # -------------------------------
    # Manual Text Input
    # -------------------------------
    if choice == "1":
        print("\nPaste your notes below.")
        print("Press ENTER twice when finished.\n")

        lines = []
        while True:
            line = input()
            if line.strip() == "":
                break
            lines.append(line)

        notes = "\n".join(lines)

    # -------------------------------
    # PDF Input
    # -------------------------------
    elif choice == "2":
        file_path = input("Enter full PDF file path: ")
        notes = extract_text_from_pdf(file_path)

    # -------------------------------
    # DOCX Input
    # -------------------------------
    elif choice == "3":
        file_path = input("Enter full DOCX file path: ")
        notes = extract_text_from_docx(file_path)

    else:
        print("❌ Invalid choice.")
        exit()

    # -------------------------------
    # Generate Summary
    # -------------------------------
    if not notes.strip():
        print("⚠ No text found or file empty.")
    else:
        print("\n⏳ Generating Summary...\n")
        summary = summarize_notes(notes)

        print("✅ Quick Revision Summary:\n")
        print(summary)
