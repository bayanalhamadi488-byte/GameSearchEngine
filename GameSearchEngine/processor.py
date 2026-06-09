import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import re
import pickle
import os

# تحميل الأدوات اللازمة من nltk
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('omw-1.4')

def clean_text(text):
    if not isinstance(text, str): return ""
    text = text.lower() # تحويل النص لـ lowercase [cite: 21]
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE) # إزالة الروابط [cite: 20]
    text = re.sub(r'[^\w\s]', '', text) # إزالة الرموز [cite: 20]
    
    tokens = text.split()
    stop_words = set(stopwords.words('english'))
    lemmatizer = WordNetLemmatizer()
    
    # إزالة stopwords والقيام بـ Lemmatization [cite: 22, 23]
    cleaned = [lemmatizer.lemmatize(w) for w in tokens if w not in stop_words]
    return " ".join(cleaned)

def process_data():
    # 1. تحميل البيانات الخام
    raw_path = 'data/raw/games_raw.csv'
    if not os.path.exists(raw_path):
        print("خطأ: ملف games_raw.csv غير موجود!")
        return

    df = pd.DataFrame()
    try:
        df = pd.read_csv(raw_path)
    except Exception as e:
        print(f"حدث خطأ أثناء قراءة الملف: {e}")
        return

    print("بدء تنظيف النصوص...")
    # 2. إنشاء الـ Corpus ودمج الوصف مع النوع لزيادة دقة البحث [cite: 95, 96, 97]
    df['clean_description'] = df['description'].apply(clean_text)
    df['clean_genre'] = df['genre'].apply(clean_text)
    df['processed_text'] = df['clean_description'] + " " + df['clean_genre'] # [cite: 99]

    # 3. بناء الفهرس المعكوس (Inverted Index) [cite: 102, 105]
    inverted_index = {}
    for idx, row in df.iterrows():
        words = set(row['processed_text'].split())
        for word in words:
            if word not in inverted_index:
                inverted_index[word] = []
            inverted_index[word].append(idx) # ربط الكلمة بـ Index اللعبة [cite: 110]

    # 4. حفظ البيانات المعالجة والفهرس [cite: 101, 108]
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('data/models', exist_ok=True)
    
    df.to_csv('data/processed/games_clean.csv', index=False)
    with open('data/models/inverted_index.pkl', 'wb') as f:
        pickle.dump(inverted_index, f)
        
    print("تم تنظيف البيانات وبناء الفهرس المعكوس بنجاح!")

if __name__ == "__main__":
    process_data()