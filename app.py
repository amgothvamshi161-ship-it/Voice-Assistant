from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import asyncio
import edge_tts
import uuid
import urllib.parse
from core.nlp_engine import analyze_intent
from skills.weather import get_weather
from skills.email_sender import send_email
from skills.news import get_top_news

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.route("/process", methods=["POST"])
def process():
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"response": "I didn't receive any text."}), 400
        
    text = data["text"]
    intent_data = analyze_intent(text)
    intent = intent_data.get("intent")
    params = intent_data.get("parameters", {})
    
    response_text = ""
    action = None
    url = None
    
    if intent == "get_weather":
        location = params.get("location", "unknown")
        response_text = get_weather(location)
            
    elif intent == "send_email":
        recipient = params.get("recipient", "")
        message = params.get("message", "")
        if recipient and message:
            response_text = send_email(recipient, message)
        else:
            response_text = "I need both a recipient and a message to send an email."
            
    elif intent == "get_news":
        response_text = get_top_news()
        
    elif intent == "play_music":
        song = params.get("song", "")
        if song:
            query = urllib.parse.quote(song)
            search_url = f"https://www.youtube.com/results?search_query={query}"
            url = search_url # default
            try:
                import requests
                import re
                html = requests.get(search_url, timeout=5).text
                video_ids = re.findall(r"watch\?v=(\S{11})", html)
                if video_ids:
                    url = f"https://www.youtube.com/watch?v={video_ids[0]}"
            except Exception as e:
                pass
                
            response_text = f"Playing {song} on YouTube for you right now."
            action = "open_url"
        else:
            response_text = "What song would you like me to play?"
            
    elif intent == "general_qa":
        response_text = params.get("answer", "I am not sure how to answer that.")
        
    else:
        response_text = "I'm not sure how to help with that yet."
        
    # Generate human-like audio using edge-tts
    audio_filename = f"response_{uuid.uuid4().hex}.mp3"
    audio_path = os.path.join(app.static_folder, audio_filename)
    
    async def generate_audio():
        communicate = edge_tts.Communicate(response_text, "en-US-AriaNeural")
        await communicate.save(audio_path)
        
    asyncio.run(generate_audio())
        
    return jsonify({
        "response": response_text,
        "audio_url": f"/{audio_filename}",
        "action": action,
        "url": url
    })

@app.route("/synthesize", methods=["POST"])
def synthesize():
    data = request.get_json()
    text = data.get("text", "")
    
    audio_filename = f"response_{uuid.uuid4().hex}.mp3"
    audio_path = os.path.join(app.static_folder, audio_filename)
    
    async def generate_audio():
        communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
        await communicate.save(audio_path)
        
    asyncio.run(generate_audio())
    return jsonify({"audio_url": f"/{audio_filename}"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
