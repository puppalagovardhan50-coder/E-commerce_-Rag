import os
import streamlit as st
from groq import Groq

from vector_store import search_products


def generate_answer(question):
    """Generate an AI answer using retrieved products and Groq."""

    # Retrieve matching products from ChromaDB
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

    # Get API key securely from Streamlit Secrets
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return "GROQ_API_KEY is missing. Please configure Streamlit Secrets."

    # Connect to Groq
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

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
3. Include prices when available.
4. Compare products when requested.
5. Do not invent product details.
6. Give a clear and helpful answer.
"""

    # Generate AI response
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=800
    )

    return response.choices[0].message.content