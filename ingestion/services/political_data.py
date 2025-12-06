import random

def get_political_activity(ticker: str):
    """
    Simulates checking Congressional Trading Data.
    In a production V2, this would connect to CapitolTrades or SenateStockWatcher APIs.
    For MVP, we simulate signals based on ticker popularity to demonstrate the feature.
    """
    # List of active trading politicians ("Whales")
    whales = ["Nancy Pelosi", "Tommy Tuberville", "Markwayne Mullin", "Josh Gottheimer", "Dan Crenshaw"]
    
    # Logic: Big tech / Defense stocks often have political activity
    high_interest_sectors = ["NVDA", "LMT", "RTX", "XOM", "MSFT", "AAPL", "PLTR", "BA"]
    
    has_activity = False
    if ticker in high_interest_sectors:
        # Higher chance for these stocks (simulated for MVP)
        has_activity = random.random() > 0.6
    else:
        # Low chance for random stocks
        has_activity = random.random() > 0.9
    
    if not has_activity:
        return {"status": "No recent filings"}
        
    # Generate plausible mock data for the MVP demo
    politician = random.choice(whales)
    action = "Purchase" if random.random() > 0.4 else "Sale"
    amount = random.choice(["$15K-$50K", "$50K-$100K", "$100K-$250K", "$1M-$5M"])
    date_offset = random.randint(1, 45)
    
    return {
        "politician": politician,
        "action": action,
        "amount": amount,
        "party": "Democrat" if politician in ["Nancy Pelosi", "Josh Gottheimer"] else "Republican",
        "date_filed": f"{date_offset} days ago",
        "impact": "HIGH" if "M" in amount else "MEDIUM"
    }