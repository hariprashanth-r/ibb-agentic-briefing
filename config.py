from dotenv import load_dotenv
import os

load_dotenv()  # reads .env into environment variables

if not os.getenv("GOOGLE_API_KEY"):
    raise RuntimeError("GOOGLE_API_KEY not found. Did you create .env?")