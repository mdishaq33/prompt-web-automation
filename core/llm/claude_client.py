"""Gemini API wrapper replacing Claude client."""

import time
import google.generativeai as genai
from config import Config


class ClaudeClient:
    """Wrapper around the Gemini API."""

    def __init__(self):
        genai.configure(api_key=Config.GEMINI_API_KEY)

        # OLD (may cause 404 model error)
        # self.client = genai.GenerativeModel("gemini-1.5-flash")

        # UPDATED model (supported)
        #self.client = genai.GenerativeModel("gemini-1.5-flash-latest")
        #self.client = genai.GenerativeModel("gemini-2.0-flash")
        #self.client = genai.GenerativeModel("gemini-pro")
        #genai.configure(api_key=Config.GEMINI_API_KEY)
        #self.client = genai.GenerativeModel("models/gemini-1.5-flash")
        #self.client = genai.GenerativeModel("gemini-1.5-flash")
        self.client = genai.GenerativeModel("gemini-1.5-flash-latest")

    def think(self, system_prompt, messages, tools):
        """Send state to Gemini and return a simple agent response."""
        for attempt, delay in enumerate(Config.RATE_LIMIT_DELAYS + [None]):
            try:
                prompt = system_prompt + "\n\nConversation:\n" + str(messages)

                response = self.client.generate_content(prompt)

                text = ""
                if response and hasattr(response, "text"):
                    text = response.text

                return {
                    "action": "done",
                    "action_input": {
                        "summary": text,
                        "success": True,
                    },
                    "thinking": text,
                    "tool_use_id": None,
                    "raw_response": response,
                }

            except Exception as e:
                if delay is None:
                    raise
                time.sleep(delay)

    def build_tool_result_message(self, tool_use_id, result):
        """Return message format compatible with agent loop."""
        return {
            "role": "user",
            "content": str(result),
        }

    def parse_resume(self, system_prompt, resume_text, tool):
        """Parse resume using Gemini."""
        prompt = system_prompt + "\n\nResume:\n" + resume_text

        response = self.client.generate_content(prompt)

        text = ""
        if response and hasattr(response, "text"):
            text = response.text

        return {
            "summary": text
        }