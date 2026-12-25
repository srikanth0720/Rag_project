# Enterprise AI Engine — Document Retrieval System

A beginner-friendly document retrieval project. The first milestone supports PDF upload, text extraction, chunking, local embeddings, FAISS similarity search, and returning relevant passages with source filenames.

## Current milestone

This version retrieves relevant passages. It does **not yet generate a natural-language answer with an LLM**. We will add that after verifying the retrieval stage.

## Requirements

- Python 3.10 or 3.11 recommended
- A modern browser
- Internet connection for the first download of the embedding model

## Accounts and database

Users must register and log in before they can upload or search. Each user only sees their own documents.

- **Users, uploaded PDF files, text chunks and embeddings** are stored in a SQL database (`Enterprise AI Engine .db`, SQLite, created automatically on first start).
- Passwords are stored as salted PBKDF2 hashes, never as plain text.
- Login uses a signed token (JWT) that the browser sends with every request.
- Pages: `login.html`, `register.html`. The workspace (`index.html`) redirects to login when you are not signed in.

Before first run, copy `.env.example` to `backend/.env` and set `SECRET_KEY`.

API endpoints: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/documents/upload`, `GET /api/documents`, `GET /api/documents/{id}/download`, `DELETE /api/documents/{id}`, `POST /api/chat/ask`.

## Run the backend (Windows)

Open Command Prompt in the project folder:

```bat
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at `http://127.0.0.1:8000`. API documentation: `http://127.0.0.1:8000/docs`.

## Run the frontend

Open a second Command Prompt in the project folder:

```bat
cd frontend
py -m http.server 5500
```

Open `http://127.0.0.1:5500` in your browser.

## Important notes

- Documents and vectors are saved in the database and survive restarts. The FAISS index is rebuilt from the database per user when needed.
- To reset everything during development, stop the backend and delete `backend/Enterprise AI Engine .db`.
- This is a local development milestone, not a production deployment.
- Before deployment, configure CORS for the real frontend URL, a hosted database (SQLite files are wiped on many free hosts), rate limiting on login, and an LLM provider if generated answers are required.
- Never commit `.env` or API keys.
