# RAG Chatbot (Gradio)

This repository supports local development with `.env` and cloud deployment using platform secrets.

## What is included

- `app.py`: Gradio app
- `.env.example`: template for local secrets
- `.gitignore`: prevents committing secrets and virtual environment files
- `requirements.txt`: dependencies for deployment

## 1) Local setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and set your key:

```env
GOOGLE_API_KEY=your_api_key_here
```

4. Run Gradio locally:

```bash
python app.py
```

5. Optional: get a public Gradio website link from your local machine:

```bash
set GRADIO_SHARE=true
python app.py
```

## 2) Push to GitHub safely

Make sure `.env` is never committed.

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

If you accidentally committed `.env` before, rotate the API key immediately and remove secret history from git.

## 3) Deploy from GitHub

### A) Hugging Face Spaces (Gradio)

- Create a new Space with SDK set to Gradio.
- Connect/select this GitHub repository.
- Add repository secret:
  - `GOOGLE_API_KEY = your_api_key_here`
- Entry file: `app.py`.

### B) Other platforms (Render, Railway, etc.)

- Build command: `pip install -r requirements.txt`
- Start command for Gradio: `python app.py`
- Set environment variable:
  - `GOOGLE_API_KEY=your_api_key_here`
- Ensure the platform exposes `PORT` (the app reads it automatically).
- Optional for a temporary public tunnel in local/dev runs:
  - `GRADIO_SHARE=true`

## Environment variables

- Required:
  - `GOOGLE_API_KEY` (or `GEMINI_API_KEY`)
- Optional:
  - `LLM_MODEL` (default: `gemini-2.5-flash`)
  - `EMBEDDING_MODEL` (default: `gemini-embedding-001`)

## Notes

- The app normalizes keys internally so either `GOOGLE_API_KEY` or `GEMINI_API_KEY` works.
- If you use older or retired model names, Gemini API returns `404 NOT_FOUND`.
