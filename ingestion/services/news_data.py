import feedparser
import urllib.parse

def get_news_data(ticker: str):
    """
    Fetches top news using Google News RSS Feed (More robust than scraping).
    """
    try:
        # Encode ticker for URL (e.g., "NVDA stock")
        query = urllib.parse.quote(f"{ticker} stock news")
        rss_url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
        
        feed = feedparser.parse(rss_url)
        
        if not feed.entries:
            return "No news found via RSS."

        # Extract top 5 headlines
        headlines = []
        limit = min(5, len(feed.entries))
        
        for item in feed.entries[:limit]:
            # RSS dates are often in 'published' field
            date_str = item.get('published', 'Unknown Date')
            headlines.append(f"- {item.title} ({date_str})")
            
        return "\n".join(headlines)
        
    except Exception as e:
        print(f"Error fetching news: {e}")
        return f"Error fetching news: {str(e)}"
