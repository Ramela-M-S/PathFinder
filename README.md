# 🚀 PathFinder AI — Dynamic Learning Trail Recommender

PathFinder AI is a modern full-stack web application designed to generate personalized, goal-driven learning paths. By analyzing a user's target career objective, current experience level, weekly time commitment, and existing skills, PathFinder calculates tailored milestone sequences and tracks progress using an interactive interface backed by persistent storage and an integrated AI Mentor.

---

## ✨ Features

- **Personalized Path Generation**: Dynamically selects learning milestones based on specified career goals and filters out already mastered skills.
- **Embedded AI Mentor**: Powered by Google Gemini API (`gemini-2.5-flash`) to provide interactive, contextual assistance and explain milestone concepts on demand.
- **SQLite Persistence**: Automatically stores learner profiles, generated roadmaps, and milestone progress in a local `app.db` SQLite database using SQLAlchemy.
- **Glassmorphic UI**: Clean, responsive frontend built with modern CSS glassmorphism, visual progress bars, interactive node completion toggles, and integrated AI chat modal.
- **Full RESTful API**: Built with FastAPI, equipped with automated Swagger documentation (`/docs`) and full CORS support.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.x, FastAPI, SQLAlchemy, SQLite, Uvicorn, Pydantic, `google-genai`, `python-dotenv`
- **Frontend**: HTML5, Modern CSS (Glassmorphism), Vanilla JavaScript (ES6+ Fetch API)

---

## 📁 Project Structure

```text
HCL/           
├── base.html            # Frontend UI template with integrated JavaScript & AI Chat
├── main.py              # FastAPI application server, endpoints & database models
├── ai_service.py        # Gemini API integration service
├── .env                 # Local environment variables (API keys)
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
