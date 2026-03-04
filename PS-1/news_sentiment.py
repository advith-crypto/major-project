from GoogleNews import GoogleNews
from textblob import TextBlob
import time

def get_crop_news_sentiment(crops):
    """
    Searches for news articles for the given list of crops and calculates average sentiment.
    Returns a dictionary {crop_name: sentiment_score}.
    Sentiment score ranges from -1 (Negative) to 1 (Positive).
    """
    googlenews = GoogleNews(lang='en', period='30d') # Last 30 days
    
    results = {}
    
    print(f"\n--- Analyzing News Sentiment for Top Crops ---")
    
    for crop in crops:
        print(f"Searching news for: {crop}...")
        googlenews.clear()
        # Search query: crop name + context keywords to get relevant agriculture news
        googlenews.search(f"{crop} crop market price agriculture news india") 
        articles = googlenews.result()
        
        if not articles:
            print(f"  No articles found for {crop}")
            results[crop] = 0.0
            continue
            
        sentiments = []
        # Analyze top 10 articles to save time
        for article in articles[:10]: 
            title = article.get('title', '')
            desc = article.get('desc', '')
            # Combine title and description for better context
            text = f"{title} {desc}"
            
            if not text.strip():
                continue

            blob = TextBlob(text)
            sentiments.append(blob.sentiment.polarity)
            
        if sentiments:
            avg_sentiment = sum(sentiments) / len(sentiments)
            results[crop] = avg_sentiment
            print(f"  Found {len(sentiments)} articles. Avg Sentiment: {avg_sentiment:.2f}")
        else:
            results[crop] = 0.0
            print(f"  No analyzable text found for {crop}")
            
        # Be nice to the API
        time.sleep(1) 
            
    return results

if __name__ == "__main__":
    # Test with some dummy crops
    test_crops = ['rice', 'wheat', 'maize', 'cotton']
    sentiments = get_crop_news_sentiment(test_crops)
    
    print("\n" + "="*40)
    print("FINAL SENTIMENT SCORES")
    print("="*40)
    for crop, score in sentiments.items():
        sentiment_label = "Neutral"
        if score > 0.1: sentiment_label = "Positive"
        elif score < -0.1: sentiment_label = "Negative"
        
        print(f"{crop.capitalize()}: {score:.2f} ({sentiment_label})")
