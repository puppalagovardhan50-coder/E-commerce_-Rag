import ollama

from vector_store import search_products

# Local Ollama model
LLM_MODEL = "llama3.2"


def generate_answer(question):
    """
    Generate an AI answer using retrieved products.
    """

    # Retrieve matching products
    products = search_products(question, limit=3)

    if not products:
        return "Sorry, no matching products were found."

    # Prepare product information
    context = ""

    for product in products:
        context += f"""
Product Name: {product.get('name', 'Unknown')}
Category: {product.get('category', 'Unknown')}
Price: {product.get('price', 0)}
Description: {product.get('description', '')}
"""

    # Create RAG prompt
    prompt = f"""
You are an intelligent E-commerce AI Shopping Assistant.

Answer the customer's question using the following product information.

PRODUCT INFORMATION:
{context}

CUSTOMER QUESTION:
{question}

Instructions:
1. Recommend relevant products.
2. Explain product features.
3. Mention product prices.
4. Do not invent product information.
5. Give a simple and helpful answer.
"""

    # Generate response using Ollama
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


def answer(question):
    """
    Main function called by app.py.
    Returns AI response and recommended products.
    """

    try:
        products = search_products(question, limit=3)

        if not products:
            return (
                "Sorry, no matching products were found.",
                []
            )

        response = generate_answer(question)

        return response, products

    except Exception as e:
        return f"Error generating answer: {e}", []


# Test RAG system independently
if __name__ == "__main__":

    while True:
        question = input("\nAsk about a product: ")

        if question.lower().strip() == "exit":
            break

        response, products = answer(question)

        print("\nAI Assistant:")
        print(response)

        print("\nRecommended Products:")

        for product in products:
            print(product)