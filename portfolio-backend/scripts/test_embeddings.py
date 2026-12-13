from sentence_transformers import SentenceTransformer

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Sample Text
text = """
I migrated multiple production AI workflows from OpenAI Assistants API
to Responses API, including conversation continuity and function calling.
"""

# Generate embedding

embedding = model.encode(text)

print("Embedding generated successfully!")
print("Vector Dimensions: ", embedding.shape)
print("First 10 values: ", embedding[:10])