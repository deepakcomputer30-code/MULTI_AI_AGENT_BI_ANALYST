import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Read API configuration
api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL")

if not api_key:
    raise ValueError("Groq API key not found!")

# Initialize Groq client
client = Groq(api_key=api_key)

# Send a test request
response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "user",
            "content": "Explain Multi AI Agents in 3 simple sentences."
        }
    ],
    temperature=0.3
)

# Display AI response
print("\n===== GROQ AI RESPONSE =====\n")
print(response.choices[0].message.content)