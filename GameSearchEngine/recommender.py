import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os

def build_search_and_recommendation():
    # 1. تحميل البيانات المعالجة
    df = pd.read_csv('data/processed/games_clean.csv')
    
    # 2. إنشاء مصفوفة TF-IDF
    # نستخدم النصوص المنظفة لبناء المصفوفة [cite: 112]
    tfidf = TfidfVectorizer()
    tfidf_matrix = tfidf.fit_transform(df['processed_text'])
    
    # 3. حساب مصفوفة التشابه (Cosine Similarity) [cite: 123]
    # هذا سيحسب التشابه بين كل لعبة وجميع الألعاب الأخرى [cite: 124]
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    # 4. حفظ النماذج لاستخدامها في واجهة Flask لاحقاً [cite: 115]
    os.makedirs('data/models', exist_ok=True)
    with open('data/models/tfidf_vectorizer.pkl', 'wb') as f:
        pickle.dump(tfidf, f)
    with open('data/models/tfidf_matrix.pkl', 'wb') as f:
        pickle.dump(tfidf_matrix, f)
    
    # حفظ نتائج التشابه في ملف CSV لاستخدامه في Tableau أو العرض السريع [cite: 128]
    sim_df = pd.DataFrame(cosine_sim)
    sim_df.to_csv('data/processed/similarity_results.csv', index=False)
    
    print("--- تم بناء نظام التوصية وحساب TF-IDF بنجاح ---")
    return tfidf, tfidf_matrix, cosine_sim, df

if __name__ == "__main__":
    build_search_and_recommendation()