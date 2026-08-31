from typing import Dict, List
from uuid import uuid4

from pydantic import BaseModel, Field


class QuizRequest(BaseModel):
    milestone_id: int
    milestone_title: str = Field(min_length=3)
    current_level: str
    known_skills: List[str] = Field(default_factory=list)


class QuizQuestion(BaseModel):
    id: str
    question: str
    options: List[str]
    skill: str


class QuizResponse(BaseModel):
    quiz_id: str
    milestone_title: str
    questions: List[QuizQuestion]


class QuizSubmission(BaseModel):
    quiz_id: str
    answers: Dict[str, int]


class AssessmentResult(BaseModel):
    score: int
    total_questions: int
    percentage: int
    weak_areas: List[str]
    revision_topics: List[str]
    next_action: str


QUIZ_SESSIONS: Dict[str, List[dict]] = {}


def infer_skills(title: str, known_skills: List[str]) -> List[str]:
    normalized_title = title.lower()
    vocabulary = {
        "http": ["HTTP methods", "status codes", "request-response cycle"],
        "network": ["network layers", "DNS", "client-server communication"],
        "node": ["Node.js runtime", "asynchronous programming", "Express routing"],
        "express": ["Express middleware", "REST endpoints", "error handling"],
        "database": ["data modeling", "SQL queries", "normalization"],
        "sql": ["SQL joins", "database design", "query optimization"],
        "docker": ["container images", "Dockerfiles", "container networking"],
        "microservice": ["service boundaries", "API communication", "deployment strategy"],
        "javascript": ["JavaScript fundamentals", "ES6 syntax", "asynchronous JavaScript"],
        "react": ["React components", "state management", "component lifecycle"],
        "state": ["application state", "data flow", "state updates"],
        "capstone": ["project architecture", "integration testing", "deployment readiness"]
    }
    skills = []
    for keyword, topics in vocabulary.items():
        if keyword in normalized_title:
            skills.extend(topics)
    if not skills:
        skills = ["core concepts", "practical application", "problem solving"]
    for skill in known_skills:
        cleaned = skill.strip()
        if cleaned and cleaned.lower() in normalized_title:
            skills.insert(0, cleaned)
    return skills[:3]


def build_question(skill: str, index: int, level: str) -> dict:
    prompts = [
        {
            "question": f"Which approach best demonstrates a solid understanding of {skill}?",
            "options": [
                f"Apply {skill} to a small real-world task and verify the outcome",
                f"Memorize definitions without using {skill}",
                "Skip fundamentals and begin with advanced tooling",
                "Copy a solution without reviewing it"
            ],
            "answer": 0
        },
        {
            "question": f"While learning {skill}, what should you do when an implementation does not behave as expected?",
            "options": [
                "Ignore the issue and continue",
                "Break the problem into smaller checks, inspect the result, and revise the approach",
                "Replace the entire project immediately",
                "Assume the tool is always wrong"
            ],
            "answer": 1
        },
        {
            "question": f"What is the most effective way to retain {skill} at the {level.lower()} level?",
            "options": [
                "Study it once and move on",
                "Avoid feedback until the milestone is complete",
                "Combine focused practice, a short project, and reflection on mistakes",
                "Use only passive video watching"
            ],
            "answer": 2
        }
    ]
    item = prompts[index % len(prompts)]
    return {"id": str(index + 1), "skill": skill, **item}


def create_quiz(payload: QuizRequest) -> QuizResponse:
    skills = infer_skills(payload.milestone_title, payload.known_skills)
    questions = [build_question(skill, index, payload.current_level) for index, skill in enumerate(skills)]
    questions.extend(build_question(skills[index % len(skills)], index + len(skills), payload.current_level) for index in range(2))
    quiz_id = str(uuid4())
    QUIZ_SESSIONS[quiz_id] = questions
    return QuizResponse(
        quiz_id=quiz_id,
        milestone_title=payload.milestone_title,
        questions=[QuizQuestion(id=q["id"], question=q["question"], options=q["options"], skill=q["skill"]) for q in questions]
    )


def evaluate_quiz(payload: QuizSubmission) -> AssessmentResult:
    questions = QUIZ_SESSIONS.pop(payload.quiz_id, None)
    if not questions:
        raise KeyError("Assessment session not found or has expired.")
    incorrect = [question for question in questions if payload.answers.get(question["id"]) != question["answer"]]
    score = len(questions) - len(incorrect)
    percentage = round((score / len(questions)) * 100)
    weak_areas = list(dict.fromkeys(question["skill"] for question in incorrect))
    revision_topics = weak_areas[:3]
    next_action = "Continue to the next milestone." if percentage >= 80 else "Review the suggested topics, then retake this assessment."
    return AssessmentResult(
        score=score,
        total_questions=len(questions),
        percentage=percentage,
        weak_areas=weak_areas,
        revision_topics=revision_topics,
        next_action=next_action
    )
