import os
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = os.getenv("GROQ_GENERAL_MODEL")


def generate_conversation_title(first_message: str) -> str:
    prompt = f"""
    Generate a consice title for a conversation based on the user's first message.
    
    Rules:
    - Maximum 6 words.
    - Capture the main topic or intent.
    - Use natural title casing.
    - Do not include quotation marks.
    - Do not provide explanations or additional text.
    - Do not use generic titles like "New Chat" or "General Discussion".
    - Never use "Tamanna", "Tamanna's", or the candidate's name in the title. Treat the portfolio owner as implicit and title the conversation using only the user's actual topic or intent.
    - Preserve the user's intended context and perspective. When the question asks about the portfolio owner's work, experience, or contributions, frame the title around that work or experience rather than turning it into a generic technical topic. Do not include the portfolio owner's name.

    User's first message:
    {first_message}
    """

    user_message = {
        "role": "user",
        "content": prompt
    }

    messages = [user_message]

    response = client.chat.completions.create(model=model, messages=messages)

    title = response.choices[0].message.content.strip()

    return title.strip('"').strip("'")
