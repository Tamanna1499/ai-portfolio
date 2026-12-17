from fastapi import FastAPI
from profile_assistant import run_profile_assistant, update_retrieval_context
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from match_jd import analyze_job_description, MatchResult
from rag import generate_query_embedding, retrieve_relevant_chunks

from database import SessionLocal
from sqlalchemy.orm import Session
from uuid import UUID

from fastapi import Depends, HTTPException
from models import Conversation, Message

from threading import Thread
from conversation_title import generate_conversation_title

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://ai-portfolio-frontend-kohl.vercel.app"
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    visitor_id: UUID
    conversation_id: UUID
    question: str

class MatchRequest(BaseModel):
    job_description: str

class CreateConversationRequest(BaseModel):
    visitor_id: UUID
    title: str | None = None

class GetConversationRequest(BaseModel):
    visitor_id: UUID


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {
        "message" : "Tamanna's Assistant is running!" 
    }

@app.post("/chat")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == request.conversation_id,
        Conversation.visitor_id == request.visitor_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    is_first_message = db.query(Message).filter(
        Message.conversation_id == request.conversation_id
    ).count() == 0

    user_message = Message(
        conversation_id = request.conversation_id,
        role="user",
        content=request.question
    )

    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    if is_first_message:
        title_thread = Thread(
            target=generate_and_save_title,
            args=(request.conversation_id, request.question),
            daemon=True
        )
        title_thread.start()

    chat_messages = db.query(Message).filter(
        Message.conversation_id == request.conversation_id
    ).order_by(Message.created_at.asc()).all()

    chat_history = [
        {
            "role": message.role,
            "content": message.content
        }
        for message in chat_messages
    ]

    recent_messages = chat_history[-6:]

    updated_context = update_retrieval_context(
        conversation.retrieval_context,
        recent_messages
    )

    conversation.retrieval_context = updated_context
    db.commit()

    retrieval_query = f"{updated_context}. {request.question}"

    # print("\n--- RETRIEVAL QUERY ---")
    # print(retrieval_query)

    query_embedding = generate_query_embedding(retrieval_query)

    retrieved_chunks = retrieve_relevant_chunks(query_embedding)

    # print("\n--- RETRIEVED CHUNKS ---")

    # for chunk, distance in retrieved_chunks:
    #     print(f"\nSource: {chunk.source}")
    #     print(f"Chunk index: {chunk.chunk_index}")
    #     print(f"Cosine distance: {distance:.4f}")
    #     print(f"Content:\n{chunk.content}")
    #     print("-" * 60)

    context = "\n\n".join(
        chunk.content for chunk, distance in retrieved_chunks
    )

    def generate_response():
        assistant_response = ""
        for chunk in run_profile_assistant(chat_history, context):
            assistant_response += chunk
            yield chunk

        if assistant_response:
            with SessionLocal() as assistant_db:
                ai_message = Message(
                    conversation_id = request.conversation_id,
                    role="assistant",
                    content=assistant_response
                )

                assistant_db.add(ai_message)
                assistant_db.commit()

    return StreamingResponse(
        generate_response(),
        media_type="text/plain"
    )


def generate_and_save_title(conversation_id: UUID, first_message: str):
    try:
        title = generate_conversation_title(first_message)

        with SessionLocal() as title_db:
            conversation = title_db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).first()

            if conversation and not conversation.title:
                conversation.title = title
                title_db.commit()

    except Exception as e:
        print(f"Failed to generate conversation title: {e}")




@app.post("/match", response_model = MatchResult)
def match_job(request: MatchRequest):
    result = analyze_job_description(request.job_description)
    return result

@app.post("/conversations")
def create_conversation(
    request: CreateConversationRequest,
    db: Session = Depends(get_db)
):
    conversation = Conversation(
        visitor_id=request.visitor_id,
        title=request.title
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "id": conversation.id,
        "visitor_id": conversation.visitor_id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at
    }


@app.get("/conversations")
def get_conversation(
    visitor_id: UUID,
    db: Session = Depends(get_db)
):
    
    conversations = db.query(Conversation).filter(visitor_id == Conversation.visitor_id).all()

    return [
        {
            "id": conversation.id,
            "visitor_id": conversation.visitor_id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at
        }
        for conversation in conversations
    ]

@app.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: UUID,
    visitor_id: UUID,
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.visitor_id == visitor_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.asc()).all()

    return [
        {
            "id": message.id,
            "conversation_id": message.conversation_id,
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at
        }
        for message in messages
    ]

@app.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: UUID,
    visitor_id: UUID,
    db: Session = Depends(get_db)
):
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.visitor_id == visitor_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    db.delete(conversation)
    db.commit()

    return {
        "message": "Conversation deleted successfully"
    }

    
# query_embedding = generate_query_embedding(request.)