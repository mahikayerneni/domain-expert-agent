from dotenv import load_dotenv
import os

load_dotenv(override=True)

print("LANGSMITH_API_KEY:", "FOUND" if os.getenv("LANGSMITH_API_KEY") else "MISSING")
