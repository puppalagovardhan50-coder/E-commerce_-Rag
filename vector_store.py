import sqlite3
import chromadb
import ollama
from pathlib import Path


# =====================================
# 1. PROJECT CONFIGURATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "shop.db"
CHROMA_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "products"
EMBEDDING_MODEL = "nomic-embed-text"


# =====================================
# 2. CONNECT TO CHROMADB
# =====================================

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

print("ChromaDB connected successfully!")
# =====================================
# 3. GENERATE OLLAMA EMBEDDINGS
# =====================================

def get_embedding(text):

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=text
    )

    return response["embeddings"][0]


# =====================================
# 4. GET PRODUCTS FROM SQLITE
# =====================================

def get_products():

    if not DB_PATH.exists():
        print("shop.db database not found!")
        return []

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM products")

        products = [
            dict(row) for row in cursor.fetchall()
        ]

        return products

    except sqlite3.Error as error:

        print("Database error:", error)
        return []

    finally:
        conn.close()


# =====================================
# 5. BUILD VECTOR DATABASE INDEX
# =====================================

def build_index(products=None):

    if products is None:
        products = get_products()

    if not products:
        print("No products available to index.")
        return

    documents = []
    ids = []
    metadatas = []
    embeddings = []

    for index, product in enumerate(products):

        # Generate unique product ID
        product_id = (
            product.get("product_id")
            or product.get("id")
            or index + 1
        )

        unique_id = f"product_{product_id}_{index}"

        # Product information
        name = str(product.get("name") or "Unknown")
        category = str(product.get("category") or "General")
        description = str(product.get("description") or "")
        price = product.get("price") or 0

        # Convert price into number
        try:
            numeric_price = float(price)
        except (ValueError, TypeError):
            numeric_price = 0.0

        # Create searchable document
        document = (
            f"Product: {name}. "
            f"Category: {category}. "
            f"Description: {description}. "
            f"Price: {numeric_price}."
        )

        # Generate embedding
        product_embedding = get_embedding(document)

        # Store information
        documents.append(document)
        embeddings.append(product_embedding)
        ids.append(unique_id)

        metadatas.append({
            "name": name,
            "category": category,
            "description": description,
            "price": numeric_price
        })

    # Insert or update ChromaDB records
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        f"Successfully indexed {len(ids)} products!"
    )


# =====================================
# 6. SEARCH PRODUCTS
# =====================================

def search_products(question, limit=3):

    if collection.count() == 0:

        print("ChromaDB is empty. Build index first.")

        return []

    # Generate question embedding
    query_embedding = get_embedding(question)

    # Search similar products
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(limit, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    products = []

    if results["metadatas"]:

        for metadata in results["metadatas"][0]:

            products.append(metadata)

    if not products:

        print("No matching products found.")

    return products


# =====================================
# 7. DISPLAY ALL INDEXED PRODUCTS
# =====================================

def show_indexed_products():

    results = search_products(
        "best laptop for daily use",
        limit=3
    )

    print("\nSearch Results:")

    if not results:
        print("No products found.")
        return

    for product in results:
        print("\nProduct:", product.get("name", "Unknown"))
        print("Category:", product.get("category", "Unknown"))
        print("Price:", product.get("price", 0))
        print("Description:", product.get("description", ""))

# ==========================================
# 8. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\nBuilding vector database...")

    build_index()

    print("\nShowing indexed products...")

    show_indexed_products()

    print("\nTesting product search...")

    results = search_products(
        "best laptop for daily use",
        limit=3
    )

    print("\nSearch Results:")

    if not results:
        print("No products found.")
    else:
        for product in results:
            print("\nProduct:", product.get("name", "Unknown"))
            print("Category:", product.get("category", "Unknown"))
            print("Price:", product.get("price", 0))
            print("Description:", product.get("description", ""))

    print("\nTesting completed!")