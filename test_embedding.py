from sentence_transformers import SentenceTransformer

# Load a local embedding model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Sample product
text = "HP laptop with 16GB RAM and 512GB SSD"

# Generate embedding
embedding = model.encode(text)

print("Embedding generated successfully!")
print("Embedding dimensions:", embedding.shape)
print("Embedding:", embedding[:5])