import json
import google.generativeai as genai
from config import GEMINI_API_KEY

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

try:
    # Use flash-lite which has much higher free tier quotas!
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
except AttributeError:
    model = None

SYSTEM_PROMPT = """
You are Nova, an advanced, friendly, and highly intelligent AI voice assistant.
Your responses must be extremely concise, conversational, and sound like a real human speaking. 
Do not use markdown, emojis, or lists. Speak in a fast, natural flow.

You must output your response EXACTLY as a JSON object with the following schema:
{
    "intent": "get_weather" | "send_email" | "get_news" | "play_music" | "general_qa",
    "parameters": {
        // for get_weather: "location" (string, leave as "unknown" if the user doesn't specify a city)
        // for send_email: "recipient" (string), "message" (string)
        // for get_news: (no parameters needed)
        // for play_music: "song" (string - the name of the song, artist, or video to play)
        // for general_qa: "answer" (string - Write your actual, conversational answer to the user's question here. Keep it brief!)
    }
}
If the user asks a general question, do not route it anywhere else. Write the direct answer in the "answer" parameter.
"""

def analyze_intent(text: str) -> dict:
    if not GEMINI_API_KEY or model is None:
        return {"intent": "general_qa", "parameters": {"answer": "I'm not connected to my brain right now."}}

    prompt = f"{SYSTEM_PROMPT}\n\nUser Command: {text}"
    
    try:
        response = model.generate_content(prompt)
        response_text = response.text
        
        if response_text.startswith("```json"):
            response_text = response_text[7:-3].strip()
        elif response_text.startswith("```"):
            response_text = response_text[3:-3].strip()
            
        result = json.loads(response_text)
        return result
    except Exception as e:
        print(f"NLP Error: {e}")
        return {"intent": "general_qa", "parameters": {"answer": "Sorry, I had a little trouble understanding that."}}
