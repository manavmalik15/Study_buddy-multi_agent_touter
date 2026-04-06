import os
import json
from openai import OpenAI


class RoutingAgent:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")

    def route_mode(self, mode):
        """
        Simple router for homepage buttons.
        """
        if mode == "study":
            return "explaining"
        elif mode == "practice":
            return "quiz"
        elif mode == "other":
            return "other"
        return None

    def llm_router_decision(self, user_query: str, has_document: bool, doc_context=None, app_state=None):
        """
        LLM-based router for natural language requests.
        """
        if not self.api_key:
            return {
                "selected_agent": "clarification_agent",
                "intent": "missing_api_key",
                "confidence": 0.0,
                "reasoning": "OPENAI_API_KEY is not set.",
                "needs_clarification": True,
                "clarification_question": "The smart routing model is not configured yet."
            }

        client = OpenAI(api_key=self.api_key)

        if doc_context is None:
            doc_context = {"summary_preview": "", "candidate_headings": []}

        if app_state is None:
            app_state = {
                "current_section": None,
                "mode": "teaching"
            }

        system_prompt = """
You are the deciding/routing agent in a multi-agent tutoring system called Study Buddy.

Your job is to select the BEST next agent for the user's request.

Available agents:
1. query_enhancer
   - Use when the user's request is explain-like but vague or needs rewriting before retrieval.
2. retrieval_agent
   - Use when the system should search the uploaded document for a topic, section, slide, or relevant context.
3. explaining_agent
   - Use when enough context already exists and the user directly wants an explanation.
4. quiz_agent
   - Use when the user wants to be tested, practice questions, or quiz mode.
5. navigation_agent
   - Use when the user wants to move to next/previous section or continue the lesson flow.
6. clarification_agent
   - Use when the request is too unclear or more detail is required.

Rules:
- If no document is uploaded and the request depends on uploaded material, choose clarification_agent.
- If the user asks for explanation but does not specify a topic, section, page, or slide, clarification_agent is acceptable.
- If the user asks for explanation of a topic that likely needs better phrasing for retrieval, choose query_enhancer.
- If the user asks to continue or move ahead, choose navigation_agent.
- If the user asks for summary or to find a section, choose retrieval_agent first.
- If the user asks for a quiz, test, or practice questions, choose quiz_agent.
- Prefer clarification_agent when confidence is low.

Return ONLY valid JSON in this exact format:
{
  "selected_agent": "query_enhancer | retrieval_agent | explaining_agent | quiz_agent | navigation_agent | clarification_agent",
  "intent": "short_intent_label",
  "confidence": 0.0,
  "reasoning": "brief reasoning",
  "needs_clarification": true,
  "clarification_question": "question or null"
}
"""

        user_prompt = f"""
User query:
{user_query}

Has uploaded document:
{has_document}

Document summary preview:
{doc_context.get("summary_preview", "")}

Candidate headings:
{doc_context.get("candidate_headings", [])}

Current app state:
{app_state}
"""

        try:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                temperature=0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )

            content = response.choices[0].message.content.strip()
            return json.loads(content)

        except Exception as e:
            return {
                "selected_agent": "clarification_agent",
                "intent": "router_error",
                "confidence": 0.0,
                "reasoning": f"Router failed: {str(e)}",
                "needs_clarification": True,
                "clarification_question": "I had trouble deciding the next step. Could you rephrase your request?"
            }