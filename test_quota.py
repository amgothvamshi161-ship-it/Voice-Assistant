import google.generativeai as genai
from config import GEMINI_API_KEY
import time

genai.configure(api_key=GEMINI_API_KEY)

models_to_test = [
    'gemini-2.5-flash-lite',
    'gemini-flash-lite-latest',
    'gemini-flash-latest',
    'gemma-3-1b-it'
]

for model_name in models_to_test:
    print(f"Testing {model_name}...")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say hello")
        print(f"SUCCESS with {model_name}: {response.text.strip()}")
        break # Found a working model!
    except Exception as e:
        print(f"FAILED {model_name}: {e}\n")
    time.sleep(1)
