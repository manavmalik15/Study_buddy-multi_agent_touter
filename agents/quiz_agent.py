from llm import LLMService


class QuizAgent:
    def __init__(self, llm_service=None, model_name=None):
        self.llm_service = llm_service or LLMService(model_name=model_name, default_temperature=0.3)

    def generate_quiz(self, retrieved_chunks, num_questions=3):
        context = "\n\n".join(retrieved_chunks[:5])

        system_prompt = """
You are a quiz-writing tutor for a study assistant called Study Buddy.
You create short, clear quizzes based only on the provided lecture context.
Return valid JSON only.
"""

        user_prompt = f"""
Create a quiz with exactly {num_questions} questions based only on the lecture context below.

Requirements:
- Return JSON with this exact top-level shape:
{{
  "title": "short quiz title",
  "questions": [
    {{
      "question": "question text",
      "type": "short_answer or multiple_choice",
      "options": ["A", "B", "C", "D"],
      "answer": "correct answer",
      "explanation": "brief explanation"
    }}
  ]
}}
- Include a mix of short_answer and multiple_choice when possible.
- For short_answer questions, use an empty list for "options".
- Use only facts supported by the lecture context.
- Keep wording student-friendly and concise.

Lecture Context:
{context}
"""

        return self.llm_service.generate_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
        )
