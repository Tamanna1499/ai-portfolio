import os
from dotenv import load_dotenv
from groq import Groq
import json
from pydantic import BaseModel, Field


load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = os.getenv("GROQ_GENERAL_MODEL")
# print("model: ", model)

with open("my_profile.json", "r") as file:
    my_profile = json.load(file)

class JobDescription(BaseModel):
    role: str | None = None
    minimum_experience: float | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    location: str | None = None
    qualification: str | None = None

class MatchResult(BaseModel):
    score: float = Field(ge=0, le=100)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    summary: str
    candidate_name: str | None = None
    experience_requirement_met: bool | None = None

def parse_job_description(jd_text):
    jd_schema = JobDescription.model_json_schema()
    system_prompt = f"""
    You are an expert HR assistant.

    Your job is to analyze job descriptions and extract
    structured information from them.

    Return ONLY valid JSON matching this schema:
    {json.dumps(jd_schema, indent=2)}

    IMPORTANT:
    Do NOT return the schema itself.
    Do NOT return fields like "properties", "title" or "type".
    Fill the schema with actual information extracted from the job description.

    If minimum experience is not mentioned, return null.
    If information for a list is missing, return an empty list.
    Do not invent information.
    """

    user_prompt = f"""
    Extract structured information from the following job description:
    
    {jd_text}.
    """

    system_message = {
        "role": "system",
        "content": system_prompt
    }

    user_message = {
        "role": "user",
        "content": user_prompt
    }

    messages = [system_message, user_message]
    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    jd_json = response.choices[0].message.content
    jd_data = json.loads(jd_json)
    data = JobDescription(**jd_data)
    return data


def match_jd_with_profile(profile, job):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
    You are an experienced technical recruiter.

    Your task is to evaluate how well a candidate's profile matches a job description.

    Candidate Profile:
    {json.dumps(profile, indent=2)}

    Job Description:
    {job.model_dump_json(indent=2)}

    Evaluate the candidate based on the following:

    1. Matching Skills: Skills required by the JD that are explicitly supported by the candidate's profile.
    2. Missing Skills: Important JD requirements that are not supported by the profile.
    3. Experience: Determine whether the candidate meets the minimum experience requirement.
    4. Match Score: Give an overall match percentage from 0 to 100 based on skills, experience, and qualifications.
    5. Summary:
    - Provide a brief recruiter-style verdict in 1-2 sentences.
    - Clearly state whether the candidate is a strong fit, moderate fit, or weak fit, and mention the most important reason.
    - Do not list every matched or missing skill.
    - Do not discuss education or experience in detail.
    - Keep the summary under 35 words.

    Rules:
    - Use only information available in the candidate profile and job description.
    - Do not assume or invent skills, experience, or qualifications.
    - Do not consider a skill matched just because it is related to another skill.
    - If information is unavailable, treat it as unknown rather than assuming it is missing.
    - Keep the evaluation objective and concise.
    - Keep the summary concise and decisive, like a recruiter's final verdict.
    - Avoid repeating information already covered by matched_skills, missing_skills, and experience_requirement_met.

    Return ONLY valid JSON matching this schema:
    {json.dumps(match_schema, indent=2)}
    """

    message = {
        "role": "user",
        "content": prompt
    }

    messages = [message]

    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    result = response.choices[0].message.content
    data = json.loads(result)
    match_score = MatchResult(**data)
    return match_score


def analyze_job_description(jd_text):
    jd_data = parse_job_description(jd_text)

    result = match_jd_with_profile(
        my_profile,
        jd_data
    )

    return result