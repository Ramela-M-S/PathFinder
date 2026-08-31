from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
import math
from starlette.responses import FileResponse

# Assessment Service Imports
from assessment import (
    AssessmentResult, QuizRequest, QuizResponse, QuizSubmission,
    create_quiz, evaluate_quiz
)

# AI Mentor Import
from ai_service import ask_ai_mentor


app = FastAPI()


# Enable CORS for local frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=FileResponse)
async def read_index():
    # Serves base.html from your project root directory
    return FileResponse("base.html")


# ---------------------------------------------------------
# DATA SCHEMAS
# ---------------------------------------------------------

class LearnerProfile(BaseModel):
    name: str = Field(..., example="Ramela")
    goal: str = Field(
        ...,
        example="I want to become a Backend Developer focused on cloud scaling"
    )
    current_level: str = Field(..., example="Beginner")
    weekly_hours: int = Field(default=5, ge=1, le=40)
    preferred_format: str = Field(default="No preference")
    known_skills: List[str] = Field(
        default_factory=list,
        example=["html", "git"]
    )


class LearningNode(BaseModel):
    id: int
    title: str
    type: str  # Course, Hands-on Lab, Project
    duration_weeks: int
    prerequisites: str
    reasoning: str
    completed: bool = False


class LearningPathResponse(BaseModel):
    learner_name: str
    target_goal: str
    total_estimated_weeks: int
    milestone_count: int
    progress_percentage: float
    nodes: List[LearningNode]


# ---------------------------------------------------------
# AI CHAT REQUEST SCHEMA
# ---------------------------------------------------------

class ChatRequest(BaseModel):
    question: str
    learner_name: str
    goal: str
    current_level: str
    known_skills: List[str] = Field(default_factory=list)
    current_topic: str = "General Learning"


# ---------------------------------------------------------
# KNOWLEDGE BASE REPOSITORY
# ---------------------------------------------------------

KNOWLEDGE_BASE = {

    "backend": [

        {
            "id": 1,
            "title": "Computer Networks & HTTP Protocols",
            "type": "Course",
            "duration_weeks": 2,
            "prerequisites": "None",
            "reasoning": "Establishes baseline communication mechanics before building RESTful API services.",
            "skills": ["networking", "http"]
        },

        {
            "id": 2,
            "title": "Node.js & Express Fundamentals",
            "type": "Course",
            "duration_weeks": 3,
            "prerequisites": "JavaScript",
            "reasoning": "Provides the foundational runtime environment for writing server-side JavaScript applications.",
            "skills": ["node.js", "javascript", "express"]
        },

        {
            "id": 3,
            "title": "Database Systems & SQL Modeling",
            "type": "Hands-on Lab",
            "duration_weeks": 3,
            "prerequisites": "None",
            "reasoning": "Core backend development requires strong relational database design and SQL querying skills.",
            "skills": ["sql", "postgresql", "databases"]
        },

        {
            "id": 4,
            "title": "Microservices & Docker Containerization",
            "type": "Project",
            "duration_weeks": 4,
            "prerequisites": "Node.js, Databases",
            "reasoning": "Directly aligns with your career objective to design scalable cloud-native architectures.",
            "skills": ["docker", "microservices", "cloud"]
        }
    ],

    "frontend": [

        {
            "id": 101,
            "title": "Modern JavaScript (ES6+)",
            "type": "Course",
            "duration_weeks": 2,
            "prerequisites": "HTML, CSS",
            "reasoning": "Solidifies core modern language patterns prior to introducing complex UI frameworks.",
            "skills": ["javascript", "es6"]
        },

        {
            "id": 102,
            "title": "React.js Component Architecture",
            "type": "Course",
            "duration_weeks": 3,
            "prerequisites": "JavaScript",
            "reasoning": "Industry-standard UI library for building modular dynamic user interfaces.",
            "skills": ["react", "react.js"]
        },

        {
            "id": 103,
            "title": "State Management Patterns",
            "type": "Hands-on Lab",
            "duration_weeks": 2,
            "prerequisites": "React.js",
            "reasoning": "Essential for maintaining clean global application state across multi-screen flows.",
            "skills": ["redux", "state management"]
        },

        {
            "id": 104,
            "title": "Full-Stack Dashboard Capstone",
            "type": "Project",
            "duration_weeks": 3,
            "prerequisites": "React.js",
            "reasoning": "Demonstrates real-world readiness by connecting React interfaces to external microservice APIs.",
            "skills": ["react", "frontend capstone"]
        }
    ]
}


DEFAULT_PATH = [

    {
        "id": 201,
        "title": "Core Domain Fundamentals",
        "type": "Course",
        "duration_weeks": 2,
        "prerequisites": "None",
        "reasoning": "Establishes baseline concepts tailored to your declared starting level.",
        "skills": []
    },

    {
        "id": 202,
        "title": "Applied Hands-on Specialization",
        "type": "Hands-on Lab",
        "duration_weeks": 3,
        "prerequisites": "Fundamentals",
        "reasoning": "Focuses directly on your targeted learning objective through practical building.",
        "skills": []
    },

    {
        "id": 203,
        "title": "Portfolio Capstone Implementation",
        "type": "Project",
        "duration_weeks": 4,
        "prerequisites": "Specialization",
        "reasoning": "Consolidates all acquired milestones into a verifiable project deliverable.",
        "skills": []
    }
]


# ---------------------------------------------------------
# LOGIC HELPERS
# ---------------------------------------------------------

def match_domain(goal_text: str) -> str:

    goal_lower = goal_text.lower()

    if any(
        k in goal_lower
        for k in ["backend", "server", "node", "api", "database"]
    ):
        return "backend"

    elif any(
        k in goal_lower
        for k in ["frontend", "react", "ui", "web design"]
    ):
        return "frontend"

    return "default"


# ---------------------------------------------------------
# GENERATE LEARNING PATH
# ---------------------------------------------------------

@app.post("/api/generate-path", response_model=LearningPathResponse)
async def generate_learning_path(profile: LearnerProfile):

    """
    Parses the learner profile, filters out already known skills
    (Skill Gap Engine), and calculates estimated duration based
    on weekly availability.
    """

    domain = match_domain(profile.goal)

    raw_nodes = KNOWLEDGE_BASE.get(domain, DEFAULT_PATH)

    # Standardize known skills to lowercase strings
    user_skills = [
        s.strip().lower()
        for s in profile.known_skills
        if s.strip()
    ]

    # Skill Gap Engine
    recommended_nodes = []

    for node in raw_nodes:

        node_skills = node.get("skills", [])

        has_skill = any(
            s in user_skills
            for s in node_skills
        )

        if not has_skill:

            recommended_nodes.append(
                LearningNode(
                    id=node["id"],
                    title=node["title"],
                    type=node["type"],
                    duration_weeks=node["duration_weeks"],
                    prerequisites=node["prerequisites"],
                    reasoning=node["reasoning"],
                    completed=False
                )
            )

    # If all nodes were skipped via skill match,
    # fallback to advanced project node
    if not recommended_nodes:

        recommended_nodes.append(
            LearningNode(
                id=999,
                title="Advanced System Optimization Capstone",
                type="Project",
                duration_weeks=4,
                prerequisites="Existing Skills",
                reasoning="You have already mastered the core skills. This advanced project pushes your knowledge further.",
                completed=False
            )
        )

    # Calculate pacing based on hours/week
    pace_factor = max(
        0.5,
        10.0 / profile.weekly_hours
    )

    total_base_weeks = sum(
        node.duration_weeks
        for node in recommended_nodes
    )

    adjusted_total_weeks = math.ceil(
        total_base_weeks * pace_factor
    )

    return LearningPathResponse(
        learner_name=profile.name,
        target_goal=profile.goal,
        total_estimated_weeks=adjusted_total_weeks,
        milestone_count=len(recommended_nodes),
        progress_percentage=0.0,
        nodes=recommended_nodes
    )


# ---------------------------------------------------------
# AI EXPLANATION
# ---------------------------------------------------------

@app.get("/api/explain/{node_id}")
async def explain_recommendation(node_id: int):

    """
    Returns extended AI reasoning for a specific learning node.
    """

    for domain in KNOWLEDGE_BASE.values():

        for item in domain:

            if item["id"] == node_id:

                return {
                    "node_id": node_id,
                    "title": item["title"],
                    "ai_explanation": (
                        f"The module '{item['title']}' was dynamically selected "
                        f"because it builds the mandatory foundation required "
                        f"for high-order competencies. "
                        f"Reasoning: {item['reasoning']}"
                    )
                }

    return {
        "node_id": node_id,
        "ai_explanation": (
            "This milestone aligns with your broader goal by reinforcing "
            "practical application and core knowledge."
        )
    }


# ---------------------------------------------------------
# 🤖 AI MENTOR CHAT (Feature 1)
# ---------------------------------------------------------

@app.post("/api/chat")
async def chat_with_ai(request: ChatRequest):

    """
    Sends the learner's question and profile information
    to PathFinder AI Mentor and returns a personalized response.
    """

    try:

        answer = ask_ai_mentor(
            question=request.question,
            learner_name=request.learner_name,
            goal=request.goal,
            current_level=request.current_level,
            known_skills=request.known_skills,
            current_topic=request.current_topic
        )

        return {
            "answer": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"AI Mentor error: {str(e)}"
        )


# ---------------------------------------------------------
# 📝 AI SKILL ASSESSMENT (Feature 2)
# ---------------------------------------------------------

@app.post("/api/assessments/generate", response_model=QuizResponse)
async def generate_assessment(payload: QuizRequest):
    return create_quiz(payload)


@app.post("/api/assessments/submit", response_model=AssessmentResult)
async def submit_assessment(payload: QuizSubmission):
    try:
        return evaluate_quiz(payload)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error))