import pandas as pd
from textblob import TextBlob
import os

def run_sentiment_analysis():
    # تحميل البيانات [cite: 130]
    df = pd.read_csv('data/processed/games_clean.csv')
    
    sentiment_results = []
    
    for idx, row in df.iterrows():
        # تقسيم التعليقات المحاكية التي وضعناها في الـ Scraper
        comments = str(row['comments']).split(" | ")
        pos_count = 0
        neg_count = 0
        
        for comment in comments:
            analysis = TextBlob(comment)
            if analysis.sentiment.polarity > 0:
                pos_count += 1
            elif analysis.sentiment.polarity < 0:
                neg_count += 1
        
        total = len(comments)
        # حساب النسب المئوية المطلوبة [cite: 132, 133]
        pos_percent = (pos_count / total) * 100
        neg_percent = (neg_count / total) * 100
        
        sentiment_results.append({
            'game_id': row.get('game_id', idx),
            'name': row['name'],
            'pos_percent': pos_percent,
            'neg_percent': neg_percent,
            'overall_sentiment': 'Positive' if pos_percent > neg_percent else 'Negative'
        })

    # حفظ النتائج لعرضها في Tableau و Flask [cite: 135]
    sentiment_df = pd.DataFrame(sentiment_results)
    sentiment_df.to_csv('data/processed/sentiment_scores.csv', index=False)
    print("--- تم تحليل المشاعر وحفظ النتائج بنجاح ---")

if __name__ == "__main__":
    run_sentiment_analysis()