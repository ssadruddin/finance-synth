from GoogleNews import GoogleNews
import datetime

def get_news_data(ticker: str):
    """
    Fetches top 5 news headlines for the ticker from the last 7 days.
    """
    try:
        # Setup GoogleNews with 'en' language and period '7d'
        googlenews = GoogleNews(lang='en', period='7d')
        googlenews.search(f"{ticker} stock")
        
        results = googlenews.result()
        
        # Extract top 5 headlines
        headlines = []
        # Safe slice in case results < 5
        limit = min(5, len(results))
        for item in results[:limit]:
            headlines.append(f"- {item['title']} ({item['date']})")
            
        return "\n".join(headlines)
    except Exception as e:
        print(f"Error fetching news: {e}")
        return f"Error fetching news: {str(e)}"
