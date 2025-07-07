import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# Load .env variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# Initialize client
client = Groq(api_key=api_key)

st.title("🚀 DevOps InsightBot (Groq + LLaMA 3)")

def test_groq():
    try:
        response = client.chat.completions.create(
            model="llama3-70b-8192",  # ✅ updated model name
            messages=[
                {"role": "system", "content": "You are a senior DevOps consultant."},
                {"role": "user", "content": "Say hello and briefly introduce yourself."}
            ],
            temperature=0.4
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Groq Error: {e}"

# Display result
st.write(test_groq())
