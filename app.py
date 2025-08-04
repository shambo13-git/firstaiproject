import streamlit as st
import PyPDF2
import docx
import openai
import os

# Set your OpenAI API key here or as environment variable key openai.api_key
openai.api_key = os.getenv("OPENAI_API_KEY") or " "

def extract_text_from_pdf(file):
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file):
    doc = docx.Document(file)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    return "\n".join(full_text)

def explain_text(text):
    prompt = (
        "You are an assistant who reads documents and explains their content in simple terms. "
        "Please provide a concise explanation of the following text:\n\n" + text
    )
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.7,
        )
        explanation = response['choices'][0]['message']['content'].strip()
        return explanation
    except Exception as e:
        return f"Error during explanation: {str(e)}"

def main():
    st.title("Document/PDF Explainer Agent")

    uploaded_file = st.file_uploader(
        "Upload a PDF or Word document to explain its content",
        type=["pdf", "docx"]
    )
    if uploaded_file is not None:
        file_type = uploaded_file.type

        # Extract text depending on file type
        if file_type == "application/pdf":
            text = extract_text_from_pdf(uploaded_file)
        elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            text = extract_text_from_docx(uploaded_file)
        else:
            st.error("Unsupported file type")
            return

        st.subheader("Extracted Text (truncated to 1000 chars):")
        st.text(text[:1000] + ("..." if len(text) > 1000 else ""))

        if st.button("Explain Document"):
            with st.spinner("Generating explanation..."):
                explanation = explain_text(text[:1500])  # Limit tokens for prompt size
                st.subheader("Explanation:")
                st.write(explanation)

if __name__ == "__main__":
    main()
