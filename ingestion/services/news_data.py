import feedparser
import urllib.parse
import time
import random

def get_news_data(ticker: str):
    """
    Targeted Financial News Scanner.
    Instead of generic 'news', we target Bloomberg, CNBC, Reuters via Google RSS.
    """
    try:
        # Random sleep to avoid rate limiting
        time.sleep(random.uniform(0.1, 0.3))
        
        # Targeted Query: Ticker + "Stock" + High Authority Sites
        # We use Google News RSS which supports boolean operators
        query = f"{ticker} stock (site:bloomberg.com OR site:cnbc.com OR site:reuters.com OR site:wsj.com OR site:yahoo.com/finance)"
        encoded_query = urllib.parse.quote(query)
        
        rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        
        feed = feedparser.parse(rss_url)
        
        # Fallback to broader search if targeted search fails
        if not feed.entries:
            fallback_query = urllib.parse.quote(f"{ticker} stock news")
            rss_url = f"https://news.google.com/rss/search?q={fallback_query}&hl=en-US&gl=US&ceid=US:en"
            feed = feedparser.parse(rss_url)

        # Extract deeper context
        headlines = []
        limit = min(7, len(feed.entries)) # Increased to 7 items for more context
        
        for item in feed.entries[:limit]:
            title = item.title
            source = item.source.get('title', 'Unknown Source')
            date = item.get('published', 'Unknown Date')
            
            # Clean up title (Google RSS often includes source in title)
            clean_title = title.split(" - ")[0]
            
            # Format: [Source] Headline (Date)
            headlines.append(f"- [{source}] {clean_title} ({date})")
            
        if not headlines:
            return "No recent significant news found."
            
        return "\n".join(headlines)
        
    except Exception as e:
        return f"Error fetching news: {str(e)}"