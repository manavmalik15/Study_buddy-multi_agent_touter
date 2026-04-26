import json
import os

from openai import OpenAI


class LLMService:
    def __init__(
        self,
        model_name="meta-llama/Llama-3.1-8B-Instruct:cheapest",
        api_key=None,
        base_url="https://router.huggingface.co/v1",
        default_temperature=0.3,
    ):
        self.model_name = model_name or os.getenv("LLM_MODEL", "gpt-4.1-mini")
        self.base_url = base_url or os.getenv("LLM_BASE_URL")
        self.api_key = api_key or self._resolve_api_key()
        self.default_temperature = default_temperature
        self.client = None

    def _resolve_api_key(self):
        if os.getenv("LLM_API_KEY"):
            return os.getenv("LLM_API_KEY")
        if os.getenv("OPENAI_API_KEY"):
            return os.getenv("OPENAI_API_KEY")
        if self._is_local_base_url():
            return "ollama"
        return None

    def _is_local_base_url(self):
        return bool(self.base_url) and (
            "localhost" in self.base_url or "127.0.0.1" in self.base_url
        )

    def is_configured(self):
        return bool(self.model_name and self.api_key)

    def generate_text(self, system_prompt, user_prompt, temperature=None, model_name=None):
        content = self._create_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            model_name=model_name,
        )
        return content.strip()

    def generate_json(self, system_prompt, user_prompt, temperature=0, model_name=None):
        content = self._create_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            model_name=model_name,
            response_format={"type": "json_object"},
        )
        return json.loads(content)

    def _create_completion(
        self,
        system_prompt,
        user_prompt,
        temperature=None,
        model_name=None,
        response_format=None,
    ):
        if not self.is_configured():
            raise RuntimeError(
                "LLM service is not configured. Set LLM_MODEL and either LLM_API_KEY "
                "or OPENAI_API_KEY. For local Ollama, set LLM_BASE_URL=http://localhost:11434/v1."
            )

        client = self._get_client()

        request_kwargs = {
            "model": model_name or self.model_name,
            "temperature": self.default_temperature if temperature is None else temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        if response_format is not None:
            request_kwargs["response_format"] = response_format

        response = client.chat.completions.create(**request_kwargs)
        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("LLM returned an empty response.")

        return content

    def _get_client(self):
        if self.client is None:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        return self.client
