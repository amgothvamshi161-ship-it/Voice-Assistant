import requests
import xml.etree.ElementTree as ET

def get_top_news(limit: int = 3) -> str:
    """
    Fetches the top news headlines from the BBC News RSS feed.
    """
    url = "http://feeds.bbci.co.uk/news/rss.xml"
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code != 200:
            return "I'm having trouble connecting to the news server right now."
            
        root = ET.fromstring(response.content)
        
        # The RSS format has <channel> -> <item> -> <title>
        items = root.findall('./channel/item')
        
        if not items:
            return "I couldn't find any news articles right now."
            
        headlines = []
        for item in items[:limit]:
            title = item.find('title')
            if title is not None and title.text:
                headlines.append(title.text)
                
        if not headlines:
            return "I couldn't read the news headlines."
            
        news_text = "Here are the top news headlines right now. "
        for i, headline in enumerate(headlines):
            news_text += f"{i+1}: {headline}. "
            
        return news_text
        
    except Exception as e:
        print(f"News API Error: {e}")
        return "I'm sorry, I encountered an error while trying to read the news."
