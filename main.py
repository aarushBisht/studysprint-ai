from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pypdf import PdfReader
from docx import Document
import io
import json
import os
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title="StudySprint AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

@app.post("/process-lecture")
async def process_lecture(
    file: UploadFile = File(...),
    subject: str = Form("General", description="The academic subject or course name for tailoring.")
):
    try:
        filename = file.filename.lower()
        contents = await file.read()
        extracted_text = ""
        
        if filename.endswith(".pdf"):
            pdf_file = io.BytesIO(contents)
            reader = PdfReader(pdf_file)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
        elif filename.endswith(".docx"):
            docx_file = io.BytesIO(contents)
            doc = Document(docx_file)
            for paragraph in doc.paragraphs:
                if paragraph.text:
                    extracted_text += paragraph.text + "\n"
        elif filename.endswith(".txt"):
            extracted_text = contents.decode("utf-8", errors="ignore")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format.")
            
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from this file.")

        prompt = f"""
        You are an expert academic tutor specializing in {subject}.
        Analyze the following lecture text and output valid JSON only (no markdown code blocks, just raw JSON) matching this exact structure:
        {{
          "revision_notes": "Condensed, high-yield revision notes written in Markdown format.",
          "practice_quiz": [
            {{
              "question": "Question text here",
              "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
              "correct_answer": "The exact correct option string from the list"
            }}
          ]
        }}
        Generate 5 rigorous practice quiz questions.

        Lecture Text:
        {extracted_text}
        """

        response = client.models.generate_content(
            model='gemini-3.6-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2
            ),
        )
        
        parsed_data = json.loads(response.text)
        return parsed_data
        
    except Exception as e:
        # This will print the exact error to your terminal window
        print(f"CRITICAL ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))