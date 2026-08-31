import os
from google import genai

# Create Gemini client using the GEMINI_API_KEY environment variable
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def ask_ai_mentor(
    question: str,
    learner_name: str,
    goal: str,
    current_level: str,
    known_skills: list[str],
    current_topic: str
):
    prompt = f"""
You are PathFinder AI Mentor, a friendly and helpful learning assistant.

You are helping a learner follow a personalized learning roadmap.

Learner information:
Name: {learner_name}
Career Goal: {goal}
Current Level: {current_level}
Known Skills: {", ".join(known_skills)}
Current Learning Topic: {current_topic}

Learner's question:
{question}

Instructions:
1. Answer the learner's question clearly and simply.
2. Adapt the explanation to their current level.
3. Relate the answer to their current learning topic whenever possible.
4. Use a simple example when useful.
5. If the learner is confused, explain step-by-step.
6. Do not overwhelm a beginner with unnecessary advanced concepts.
7. Encourage the learner to continue learning.

Return only the helpful response for the learner.
"""

    response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=prompt,
    config={
        "tools": []
    }
)

    return response.text