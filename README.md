# Night Owl RAG Dashboard

Production-ready full-stack RAG system with a Django REST backend and a React + Tailwind frontend.

## Structure
- backend: Django + DRF API with scraper, RAG pipeline, and Groq LLM fallback.
- frontend: React + Vite + Tailwind glassmorphism UI.

## Environment
Create a .env file in the repo root:

- GROQ_API_KEY_1
- GROQ_API_KEY_2
- MONGODB_URL
- DEFAULT_SOURCE_URL

## Backend (Django)
1. Create a virtual environment.
2. Install dependencies:
   - pip install -r backend/requirements.txt
3. Run:
   - python backend/manage.py migrate
   - python backend/manage.py runserver 8000

## Frontend (React)
1. Install dependencies:
   - npm install --prefix frontend
2. Run:
   - npm run --prefix frontend dev

## API Endpoints
- POST /api/sync { source_url }
- POST /api/chat { question }
