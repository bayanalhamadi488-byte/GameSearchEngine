import pandas as pd
from collections import Counter
import os

def run_eda_mining():
    # 1. تحميل البيانات
    df_clean = pd.read_csv('data/processed/games_clean.csv')
    df_sentiment = pd.read_csv('data/processed/sentiment_scores.csv')
    
    # دمج بيانات الألعاب مع نتائج تحليل المشاعر والتقييمات
    df_combined = pd.merge(df_clean, df_sentiment, on='name')

    # --- A. تحليل أكثر الكلمات شيوعاً (عام) ---
    all_words = " ".join(df_clean['processed_text']).split()
    word_freq = Counter(all_words).most_common(20)
    pd.DataFrame(word_freq, columns=['Word', 'Frequency']).to_csv('data/processed/top_words.csv', index=False)

    # --- B. الإبداع: ما الذي يفيد شركة الألعاب؟ (The Success Formula) ---
    # نأخذ أفضل 20% من الألعاب بناءً على التقييم والمشاعر الإيجابية
    top_tier_games = df_combined.nlargest(int(len(df_combined)*0.2), 'pos_percent')
    
    # استخراج الكلمات المفتاحية من الألعاب "الناجحة" فقط
    success_words = " ".join(top_tier_games['processed_text']).split()
    success_word_freq = Counter(success_words).most_common(15)
    
    # حفظ هذه "الكلمات الذهبية" لمساعدة المبرمجين في تطوير ألعابهم
    success_df = pd.DataFrame(success_word_freq, columns=['Success_Feature', 'Strength'])
    success_df.to_csv('data/processed/success_recipe.csv', index=False)

    # --- C. تحليل الأنواع (أين يجب أن تستثمر الشركة؟) ---
    all_genres = []
    for g in df_clean['genre'].dropna():
        all_genres.extend([x.strip() for x in g.split(',')])
    
    genre_freq = Counter(all_genres).most_common(10)
    pd.DataFrame(genre_freq, columns=['Genre', 'Count']).to_csv('data/processed/top_genres.csv', index=False)

    # --- D. تحليل المشاعر لكل نوع (Genre Sentiment Analysis) ---
    genre_sentiment = []
    for genre, count in genre_freq:
        avg_pos = df_combined[df_combined['genre'].str.contains(genre, na=False)]['pos_percent'].mean()
        genre_sentiment.append({'Genre': genre, 'Average_Positive_Sentiment': avg_pos})
    
    pd.DataFrame(genre_sentiment).to_csv('data/processed/genre_sentiment.csv', index=False)

    print("--- تم الانتهاء من استخراج 'خريطة نجاح الألعاب' ---")
    print("تم إنشاء ملف success_recipe.csv خصيصاً لمساعدة المبرمجين.")

if __name__ == "__main__":
    run_eda_mining()