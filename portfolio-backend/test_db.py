
import uuid

from database import SessionLocal
from models import Conversation, Message

db = SessionLocal()

try:
    # Create a conversation
    conversation = Conversation(
        visitor_id=uuid.uuid4(),
        title="Test conversation"
    )

    # Add messages to the conversation
    conversation.messages = [
        Message(
            role="user",
            content="Hello!"
        ),
        Message(
            role="assistant",
            content="Hello! How can I help?"
        )
    ]

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    print("Conversation created:", conversation.id)

    # Retrieve the conversation
    saved_conversation = db.get(
        Conversation,
        conversation.id
    )

    print("Conversation title:", saved_conversation.title)

    # Retrieve its messages
    for message in saved_conversation.messages:
        print(message.role, ":", message.content)

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
