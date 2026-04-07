# MediScanner AI - Intelligent Medical Report Analyzer

MediScanner AI is an intelligent web application that simplifies complex medical reports into easy-to-understand summaries in English, Hindi, and Marathi.

## Features
- **Secure Authentication**: User signup, login, and session management.
- **Intelligent OCR**: Extracts text from PDFs and images (JPG/PNG).
- **Smart Summarization**: Converts jargon-heavy reports into simple, 5-8 line summaries.
- **Multi-language Support**: Summaries available in English, Hindi, and Marathi.
- **Voice Reader**: Listen to the summary in your selected language.
- **PDF Download**: Save the simplified report for future reference.
- **History Tracking**: View past analysis anytime from your dashboard.

## Tech Stack
- **Backend**: Python (Flask)
- **Database**: SQLite
- **OCR**: pdfplumber, pytesseract
- **Summarization**: Rule-based AI logic
- **Translation**: deep-translator
- **TTS**: gTTS
- **Frontend**: HTML, CSS, JavaScript (Modern UI)

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- Tesseract OCR (Required for image analysis)
  - Windows: [Download Tesseract](https://github.com/UB-Mannheim/tesseract/wiki) and add to System PATH.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
cd backend
python app.py
```

### 4. Access the Website
Open your browser and go to:
`http://127.0.0.1:5000`

## How to Use
1. **Signup**: Create a new account.
2. **Login**: Access your dashboard.
3. **Upload**: Click "Analyze Report" and upload your medical file.
4. **Simplify**: Choose your language and click "Analyze & Simplify".
5. **Listen/Save**: Use the Voice button to listen or Download PDF to save.

---
Developed with ❤️ by Gemini CLI
