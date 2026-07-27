# Indoor Sports RAG Chatbot — Hosted API Version

A simple RAG chatbot built with:

- LangChain
- Streamlit
- Groq hosted LLM API
- Sentence Transformers embeddings
- Chroma vector database

This version does **not** require Ollama.

## Architecture

1. Upload PDF, DOCX, TXT, or CSV club files.
2. Extract and split the text into chunks.
3. Create embeddings locally with `all-MiniLM-L6-v2`.
4. Store chunks and vectors in Chroma.
5. Retrieve the most relevant chunks for each question.
6. Send only the question and retrieved context to Groq's hosted model.
7. Display the grounded answer and source file names.

## 1. Create a Groq API key

Create an account in the Groq Console and generate an API key.

Never put the real key directly inside `app.py` or commit it to GitHub.

## 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure the API key locally

Create this file:

```text
.streamlit/secrets.toml
```

Add:

```toml
GROQ_API_KEY = "your_real_groq_api_key"
```

You can copy `.streamlit/secrets.toml.example` and rename the copy to
`secrets.toml`.

For quick local testing, the app also allows entering the API key in the
sidebar. That key remains only in the current Streamlit browser session.

## 5. Start the application

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

## Public deployment on Streamlit Community Cloud

1. Push the project to GitHub.
2. Do not upload `.streamlit/secrets.toml`.
3. Create a Streamlit Community Cloud app from the repository.
4. Open **Advanced settings**.
5. Paste this into **Secrets**:

```toml
GROQ_API_KEY = "your_real_groq_api_key"
```

6. Set `app.py` as the entry point and deploy.

## Current model choices

- Hosted answer model: `llama-3.1-8b-instant`
- Local embedding model: `sentence-transformers/all-MiniLM-L6-v2`

The Groq model name can be changed later if the provider updates its supported
model list.

## Important limitations

- Groq free-tier requests are rate-limited.
- Streamlit Community Cloud has resource limits.
- Chroma data stored on the app filesystem is not guaranteed to remain forever
  after cloud restarts.
- In this MVP, the administrator may need to upload and process the club file
  again after a restart.
- Scanned image PDFs require OCR and are not supported in this simple version.

A later version can use Supabase/pgvector for permanent cloud vector storage.
