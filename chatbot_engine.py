
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


class FAQChatbot:

    def __init__(self, faq_file="faqs.json"):
        self.faq_file = faq_file

        with open(faq_file, "r", encoding="utf-8") as file:
            self.faqs = json.load(file)

    def get_response(self, question, history=None):

        question = question.strip()

        if not question:
            return "Please enter a question."

        # Check exact FAQ matches for standalone questions
        if not history:
            for faq in self.faqs:
                if question.lower() == faq["question"].lower():
                    return faq["answer"]

        try:
            contents = []

            # Add previous conversation
            if history:
                for message in history:
                    role = message["role"]

                    if role == "assistant":
                        role = "model"

                    contents.append({
                        "role": role,
                        "parts": [{"text": message["content"]}]
                    })

            # Add the latest question
            contents.append({
                "role": "user",
                "parts": [{"text": question}]
            })

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=contents
            )

            if response.text:
                return response.text

            return "Sorry, I couldn't generate a response."

        except Exception as e:
            return f"AI response error: {e}"
