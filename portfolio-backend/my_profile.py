import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import time
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document
import json

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found")

client = Groq(api_key=my_api_key)

model = os.getenv("GROQ_GENERAL_MODEL")
print("model: ", model)

# Part 1: Read resume from pdf/docx file
def read_pdf(filepath):
    reader = PdfReader(filepath)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text

def read_docx(filepath):
    reader = Document(filepath)
    text = ""
    for paragraph in reader.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in reader.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text

def read_resume(filepath):
    if filepath.suffix.lower() == ".pdf":
        return read_pdf(filepath)
    elif filepath.suffix.lower() == ".docx":
        return read_docx(filepath)
    else:
        return None


# Part 2: MY PROFILE SCHEMA
# class Skill(BaseModel):
#     technology: str | None = None
#     proficiency: str | None = None
#     experience_context: list[str] = Field(default_factory=list)

# class Achievement(BaseModel):
#     accomplishment: str | None = None
#     measurable_impact: str | None = None


class Experience(BaseModel):
    company: str | None = None
    designation: str | None = None
    duration: str | None = None
    responsibilities: list[str] = Field(default_factory=list)
    skills_used: list[str] = Field(default_factory=list)

class Project(BaseModel):
    name: str | None = None
    description: str | None = None
    tech_stack: list[str] = Field(default_factory=list)

class Education(BaseModel):
    degree: str | None = None
    institution: str | None = None
    duration: str | None = None
    graduation_year: int | None = None

class MyProfile(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    linkedin: str | None = None
    github: str | None = None
    professional_summary: str | None = None
    work_experiences: list[Experience] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


my_profile_schema = MyProfile.model_json_schema()

# Part 3: Design agent to extract the json for my_profile
def parse_resume(resume):
    
    system_prompt = """
    1. You are an expert personal profile information extractor.

    2. Extract relevant information from the provided resume and populate the predefined {my_profile_schema} schema.

    3. Instructions:
    - Understand the meaning of the content, not just section headings.
    - Extract information about personal details, professional summary, work experience, skills, projects, education, and achievements.
    - Include internships under work experiences.
    - Extract skills mentioned across the entire resume, including projects and work experience.
    - Map the extracted information to the appropriate schema fields.
    - For education, extract every qualification, including degree, institution, duration, and grade wherever available.
    - For projects, extract every distinct project, including its name, description, and technologies used wherever available.
    - Look for education and project information throughout the resume, including sections appearing near the end.
    - Return skills as a flat list of strings, not as an object or dictionary.
    - Do not group skills into categories such as languages, frameworks, databases, or tools.
    - For each work experience, extract the complete designation, employment duration, and all distinct responsibilities.
    - Do not summarize multiple responsibilities into only a few broad statements.
    - Preserve important technical contributions, implementations, migrations, integrations, and measurable impact.

    4. Output Format:
    Return structured output strictly matching the provided Pydantic schema in JSON format.

    5. Important Rules:
    - Do not invent or assume information.
    - Use None for unavailable optional values.
    - Use empty lists when no information is available.
    - Preserve factual details and context from the resume.
    - Do not omit relevant information.
    - Do not skip entries simply because they appear in an unexpected section or format.
    """


    user_prompt = f"""
    Parse the following resume:
    {resume}
    """

    message_system = {
        "role": "system",
        "content": system_prompt
    }

    message_user = {
        "role": "user",
        "content": user_prompt
    }

    messages = [message_system, message_user]
    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    my_profile = MyProfile(**data)
    with open("my_profile.json", "w") as file:
        file.write(my_profile.model_dump_json(indent=2))
    return my_profile

# Part 4: Upload resume
def create_my_profile():
    resume = Path("resumes/TAMANNA_RESUME.pdf")
    if resume.suffix.lower() not in [".pdf", ".docx"]:
        raise ValueError("File Type not supported")

    resume_text = read_resume(resume)
    print("Resume text: ", resume_text)


    # LLM Call 1
    my_profile = parse_resume(resume_text)
    print("\nMy Profile: ", my_profile.model_dump_json(indent=2))
    return my_profile

create_my_profile()