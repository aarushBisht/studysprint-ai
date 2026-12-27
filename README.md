# StudySprint AI

FastAPI and Tailwind CSS web app that generates revision notes and quizzes from uploaded lecture files using the Gemini API.

## Quick Start
1. Install dependencies: pip install fastapi uvicorn python-multipart google-genai pypdf python-docx python-dotenv
2. Create a .env file from .env.example and add your GEMINI_API_KEY.
3. Run: uvicorn main:app --reload
4. Open http://127.0.0.1:8000 in your browser.

## Notes & Limitations
- Built as a hackathon prototype; add auth and file-size/rate limits before public deployment.
- Keep real API keys out of version control.
