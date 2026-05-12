import requests
from config import OPENWEATHERMAP_API_KEY

def get_location_from_ip() -> str:
    """Attempts to get the user's city based on their IP address."""
    try:
        res = requests.get("https://ipapi.co/json/", timeout=3)
        if res.status_code == 200:
            data = res.json()
            city = data.get("city")
            if city:
                return city
    except:
        pass
    return "London" # Default fallback if everything fails

def get_weather(location: str) -> str:
    """
    Fetches the current weather for a given location using OpenWeatherMap API.
    """
    if not OPENWEATHERMAP_API_KEY or OPENWEATHERMAP_API_KEY == "your_openweathermap_api_key_here":
        return "Weather API key is not configured."
        
    if location == "unknown" or not location.strip():
        location = get_location_from_ip()
        
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": location,
        "appid": OPENWEATHERMAP_API_KEY,
        "units": "metric"
    }
    
    try:
        response = requests.get(base_url, params=params)
        data = response.json()
        
        if response.status_code == 200:
            description = data['weather'][0]['description']
            temp = data['main']['temp']
            return f"The weather in {location} is {description} with a temperature of {int(temp)} degrees."
        else:
            return f"Sorry, I couldn't get the weather for {location}."
    except Exception as e:
        print(f"Weather API Error: {e}")
        return "I encountered an error while trying to fetch the weather."
