import re

from vector_store import collection, create_embedding


def search_products(question, limit=3):

    total = collection.count()

    if total == 0:
        print("ChromaDB is empty!")
        return []

    # Generate question embedding using Ollama
    query_embedding = create_embedding(question)

    # Retrieve products from ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=total,
        include=["metadatas", "distances"]
    )

    products = results.get("metadatas", [[]])[0] or []

    # Fallback: retrieve stored product metadata
    if not products:
        stored = collection.get(
            include=["metadatas"]
        )
        products = stored.get("metadatas", []) or []

    if not products:
        print("No product metadata found in ChromaDB.")
        return []

    # Remove duplicate products
    unique_products = {
        str(p["product_id"]): p
        for p in products
        if p and p.get("name")
    }

    products = list(unique_products.values())

    # Detect budget in the question
    match = re.search(
        r"(?:under|below|less than|within)\s*₹?\s*([\d,]+)",
        question.lower()
    )

    if match:
        budget = float(match.group(1).replace(",", ""))

        products = [
            p for p in products
            if float(p.get("price", 0)) <= budget
        ]

    return products[:limit]