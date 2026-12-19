import streamlit as st

from database import init_db, get_all_products
from rag import answer
from vector_store import build_index, collection



st.set_page_config(
    page_title="E-commerce RAG Assistant",
    page_icon="🛒"
)

st.title("E-commerce AI Shopping Assistant")

# Initialize database
init_db()

# Build product vector index
products_data = get_all_products()

print("products loaded:", len(products_data))
print(products_data)

if collection.count() != len(products_data):
    build_index(products_data)
    
st.success(
    f"Database connected! {collection.count()} products indexed."
)

st.success("Product database connected successfully!")

question = st.text_input(
    "Ask your shopping question"
)

if st.button("Search"):

    if question.strip():

        try:
            with st.spinner("AI is searching products..."):

                response, products = answer(question)

            st.subheader("AI Response")
            st.write(response)

            st.subheader("Recommended Products")

            for product in products:

                st.write("###", product["name"])
                st.write("Category:", product["category"])
                st.write("Description:", product["description"])
                st.write("Price: ₹", product["price"])
                st.divider()

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please enter a question.")