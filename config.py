import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration Settings
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY")

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

# Assistant Settings
ASSISTANT_NAME = "Nova"
WAKE_WORD = "nova"
