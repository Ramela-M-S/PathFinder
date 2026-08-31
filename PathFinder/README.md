# 🚀 PathFinder AI — Dynamic Learning Trail Recommender

PathFinder AI is a modern full-stack web application designed to generate personalized, goal-driven learning paths. By analyzing a user's target career objective, current experience level, weekly time commitment, and existing skills, PathFinder calculates tailored milestone sequences and tracks progress using an interactive interface backed by persistent storage.

---

## ✨ Features

- **Personalized Path Generation**: Dynamically selects learning milestones based on specified career goals and filters out already mastered skills.
- **SQLite Persistence**: Automatically stores learner profiles, generated roadmaps, and milestone progress in a local `app.db` SQLite database using SQLAlchemy.
- **Glassmorphic UI**: Clean, responsive frontend built with modern CSS glassmorphism, visual progress bars, and real-time interactive updates.
- **Interactive Explanations**: Provides AI-driven pedagogical insights into why specific modules were recommended.
- **Full RESTful API**: Built with FastAPI, equipped with automated Swagger documentation (`/docs`) and full CORS support.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.x, FastAPI, SQLAlchemy, SQLite, Uvicorn, Pydantic
- **Frontend**: HTML5, Modern CSS (Glassmorphism), Vanilla JavaScript (ES6+ Fetch API)

---

## 📁 Project Structure

```text
HCL/           
├── base.html            # Frontend UI template with integrated JavaScript
├── main.py              # FastAPI application server & database models
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
