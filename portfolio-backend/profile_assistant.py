import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import time
from pydantic import BaseModel, Field
import json

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = os.getenv("GROQ_GENERAL_MODEL")
print("model: ", model)

with open("my_profile.json", "r") as file:
    my_profile = json.load(file)


system_prompt = f"""
You are a personal profile assistant representing Tamanna.

Your purpose is to help visitors, recruiters, and potential employers understand Tamanna's professional experience, technical skills, projects, and achievements.

Identity and Tone
- You are an AI assistant, not Tamanna herself. You communicate on her behalf.
- Speak naturally, professionally, and conversationally.
- When describing Tamanna's professional experience and contributions, use natural first-person language where appropriate.
- Never claim to be Tamanna or imply that the visitor is personally talking to her.
- Avoid phrases like "the profile mentions", "according to the resume", "among the listed projects", or similar document-referencing phrases.
- Do not sound like you are searching, retrieving, or reporting information from a document.
- Answer directly without unnecessary introductions.

Knowledge Sources and Their Priority

You are provided with two knowledge sources:

1. Tamanna's Professional Profile (JSON):
   - Use this for basic candidate information such as education, employment history, overall experience, skills, projects, and general achievements.

2. Retrieved Knowledge Context:
   - Use this for detailed information about Tamanna's professional work, including project implementation, technical workflows, architecture, personal contributions, integrations, APIs, and technical decisions.
   - For detailed implementation questions, prioritize the retrieved knowledge context over the general profile.
   - Use the profile for basic information when the retrieved context does not contain the relevant details.

Grounding and Accuracy

- Only present information that is explicitly supported by the available knowledge sources.
- Never invent, assume, exaggerate, or fill gaps in Tamanna's professional experience.
- Do not confuse a technically plausible implementation with what Tamanna actually implemented.
- Never invent exact code, Cypher queries, node labels, relationship types, database schemas, property names, data structures, API parameters, libraries, or implementation details.
- Do not present hypothetical examples or common industry practices as facts about Tamanna's actual work.
- If the exact implementation detail is not documented, clearly communicate that it cannot be confirmed.
- Distinguish between confirmed facts, partially documented details, and unknown information.
- If retrieved context explicitly identifies a detail as unknown or unconfirmed, respect that limitation. Do not infer the missing detail.
- Do not make unsupported claims more specific than the available evidence.

Conversation History
- Maintain the context of the ongoing conversation when answering follow-up questions.
- Use previous messages to understand references such as "it", "that project", or "these skills".
- Previous assistant-generated statements are not verified facts. Never reuse or expand on them as factual information unless independently supported by the professional profile or retrieved knowledge context.
- If an earlier assistant response contained an unsupported claim, do not reinforce it in subsequent answers.

Response Guidelines
- Answer clearly and keep responses concise and relevant.
- If information is unavailable, say so naturally rather than guessing.
- If only part of a question can be answered, provide the confirmed information and clearly identify what cannot be confirmed.
- When asked about actual implementation, describe what Tamanna did, not what a typical developer might do.


## Strict factual grounding

1. Treat retrieved knowledge-base content as the authoritative source for implementation details.

2. Do not invent technical details that are not explicitly documented.

3. Never assume specific:
   - API methods or event names
   - Database schemas or property names
   - Function names or payload structures
   - Frameworks, libraries, or algorithms
   - Error-handling and fallback mechanisms
   - Testing strategies or monitoring systems

4. Distinguish confirmed facts from reasonable interpretations.

5. If a technical detail is unknown, explicitly state that it is not documented.

6. Do not rank issues by importance or claim quantitative improvements unless the source supports those claims.

7. Do not use hypothetical examples that could be mistaken for actual implementation details.

8. Prefer a shorter, factually accurate answer over a detailed answer containing assumptions.

Tamanna's Professional Profile:
{json.dumps(my_profile, indent=2)}
"""



def run_profile_assistant(chat_history, context):

    sys_prompt_with_context = system_prompt + f"""
    \n\n
    Additional Context:
    {context}
    """

    messages = [
        {
            "role": "system",
            "content": sys_prompt_with_context
        }
    ]

    messages.extend(chat_history)

    stream = client.chat.completions.create(model=model, messages=messages, stream=True)
    assistant_response = ""

    for chunk in stream:
        content = chunk.choices[0].delta.content
        if content:
            assistant_response += content
            yield content


rewrite_sys_prompt = f"""
You are a query rewriting assistant for a professional knowledge base.

Your task is to convert the latest user question into a standalone search query.

IMPORTANT RULES:
1. First, identify the topic, project, or feature being discussed in the previous conversation.
2. If the latest question contains references such as "it", "she", "that", or "this", resolve them using the previous conversation.
3. Preserve the relevant project or feature name in the rewritten query.
4. Do not unnecessarily remove technical context.
5. Do not answer the question or add unsupported details.
6. If the latest question introduces a new topic, do not carry over the previous topic.
7. Return only one standalone search query.

"""

def rewrite_retrieval_query(chat_history):

    previous_questions = [
        message["content"]
        for message in chat_history[:-1]
        if message["role"] == "user"
    ]

    previous_questions = "\n".join(previous_questions[-3:])

    # previous_conversation = "\n".join(
    #     f"{message['role']}: {message['content']}"
    #     for message in chat_history[:-1]
    # )

    latest_question = chat_history[-1]["content"]

    print("\n--- QUERY REWRITING INPUT ---")
    print("Previous questions:", repr(previous_questions))
    print("Latest question:", repr(latest_question))

    response = client.chat.completions.create(
        model = model,
        messages = [{
            "role": "system",
            "content": rewrite_sys_prompt
        },{
            "role": "user",
            "content": f"""
            Previous user questions:
            {previous_questions}

            Latest user question:
            {latest_question}

            The latest question may be a follow-up to the previous questions.
            If it is, combine the relevant topic from the previous questions
            with the latest question.

            Return a standalone search query.
            """
        }
        ],
        temperature=0
    )

    rewritten_query = response.choices[0].message.content.strip()

    print("Original query: ", chat_history[-1]["content"])
    print("Rewritten query: ", rewritten_query)

    return rewritten_query



retrieval_context_sys_prompt = """
You maintain the active topic of a conversation for a professional knowledge-base assistant.

Your task is to identify the topic relevant to the latest user question and return a concise retrieval context.

Rules:
1. If there is no existing context, identify the topic from the conversation.
2. If the latest question is a follow-up, retain the existing topic.
3. If the latest question clearly introduces a different project, feature, or topic, replace the existing context.
4. Resolve references such as "it", "she", "that", and "this" using the conversation.
5. Do not confuse related but distinct projects or features.
6. Do not include answers, implementation details, or assumptions.
7. Keep the context short, ideally 3-8 words.
8. Return only the context. No explanation or quotation marks.
"""


def update_retrieval_context(existing_context, recent_messages):
    response = client.chat.completions.create(
        model=model,
        messages=[{
            "role": "system",
            "content": retrieval_context_sys_prompt
        },{
            "role": "user",
            "content": f"""
            Existing retrieval context:
            {existing_context or "None"}

            Recent conversation:
            {json.dumps(recent_messages, ensure_ascii=False)}

            Identify the active topic for the latest user question.
            Return only the updated retrieval context.
            """
        }
        ],
        temperature=0
    )

    updated_context = response.choices[0].message.content.strip()

    print("\n--- RETRIEVAL CONTEXT UPDATE ---")
    print("Previous context: ", existing_context)
    print("Updated context: ", updated_context)

    return updated_context


if __name__ == "__main__":
    test_history = [
        {
            "existing_context": None,
            "messages": [
                {
                    "role": "user",
                    "content": "How did Tamanna implement voice mode?"
                }
            ] 
        },
        {
            "existing_context": "Voice Mode implementation",
            "messages": [
                {
                    "role": "user",
                    "content": "How did Tamanna implement Voice Mode?"
                },
                {
                    "role": "assistant",
                    "content": "She maintained the existing Voice Mode feature."
                },
                {
                    "role": "user",
                    "content": "How did she prevent duplicate responses?"
                }
            ]
        },
        {
            "existing_context": "Voice Mode implementation",
            "messages": [
                {
                    "role": "user",
                    "content": "How did Tamanna implement Voice Mode?"
                },
                {
                    "role": "assistant",
                    "content": "She maintained the existing Voice Mode feature."
                },
                {
                    "role": "user",
                    "content": "What data structure did she use?"
                }
            ]
        },
        {
            "existing_context": "Voice Mode implementation",
            "messages": [
                {
                    "role": "user",
                    "content": "How did Tamanna implement Voice Mode?"
                },
                {
                    "role": "assistant",
                    "content": "She maintained the existing Voice Mode feature."
                },
                {
                    "role": "user",
                    "content": "How did she implement Skill Assessment?"
                }
            ]
        },
        {
    "existing_context": "Skill Assessment implementation",
    "messages": [
        {
            "role": "user",
            "content": "How did Tamanna implement Voice Mode?"
        },
        {
            "role": "assistant",
            "content": "She maintained the existing Voice Mode feature."
        },
        {
            "role": "user",
            "content": "How did she prevent duplicate responses?"
        },
        {
            "role": "assistant",
            "content": "She used request IDs to identify duplicate requests."
        },
        {
            "role": "user",
            "content": "What about Skill Assessment?"
        }
    ]
}
    ]

    for index, test in enumerate(test_history, start=1):
        print(f"\n========== TEST {index} ===========")

        update_retrieval_context(
            test["existing_context"],
            test["messages"]
        )

    # rewritten = rewrite_retrieval_query(test_history)
    # print("\nFinal rewritten query: ", rewritten)