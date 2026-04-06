import subprocess


class ExplainingAgent:
    def __init__(self, model_name="mistral:latest"):
        self.model_name = model_name

    def generate_full_lesson(self, retrieved_chunks):
        context = "\n\n".join(retrieved_chunks[:5])

        prompt = f"""
You are a patient, encouraging professor teaching a student from lecture slides.

Your job:
- Teach the uploaded lecture as if the student wants to learn the whole topic
- Start naturally like a teacher
- Identify the main topic from the lecture context
- Explain the material in a clear order from basic ideas to more detailed ideas
- Keep it structured and easy to follow
- Do not mention "chunks" or "retrieval"
- Do not dump raw notes
- Sound like a professor teaching a student step by step

Lecture Context:
{context}

Please format the lesson like this:
1. Title of today's topic
2. Short introduction
3. Main ideas explained clearly
4. Why this topic matters
5. A short recap at the end

Start with:
"Alright dear student, today we are going to learn about ..."
"""

        result = subprocess.run(
            ["ollama", "run", self.model_name],
            input=prompt,
            text=True,
            capture_output=True
        )

        return result.stdout.strip()

    def answer_followup(self, question, retrieved_chunks):
        context = "\n\n".join(retrieved_chunks[:5])

        prompt = f"""
You are a helpful professor answering a student's follow-up question about a lecture.

Rules:
- Use only the lecture context below
- Be clear, warm, and direct
- Answer like a teacher, not like a chatbot
- If the lecture does not clearly contain the answer, say so honestly

Student question:
{question}

Lecture Context:
{context}
"""

        result = subprocess.run(
            ["ollama", "run", self.model_name],
            input=prompt,
            text=True,
            capture_output=True
        )

        return result.stdout.strip()