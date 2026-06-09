from flask import Flask, render_template, request
import pandas as pd
import pickle
import os
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# تحميل البيانات والنماذج
df = pd.read_csv('data/processed/games_clean.csv')
sentiment_df = pd.read_csv('data/processed/sentiment_scores.csv')

with open('data/models/inverted_index.pkl', 'rb') as f:
    inverted_index = pickle.load(f)

with open('data/models/tfidf_vectorizer.pkl', 'rb') as f:
    tfidf_vectorizer = pickle.load(f)

with open('data/models/tfidf_matrix.pkl', 'rb') as f:
    tfidf_matrix = pickle.load(f)

# --- وظيفة البحث (Search Engine) ---
def search_games(query):
    query = query.lower().split()
    game_indices = set()
    
    # استخدام Inverted Index للوصول السريع
    for word in query:
        if word in inverted_index:
            if not game_indices:
                game_indices = set(inverted_index[word])
            else:
                game_indices = game_indices.intersection(set(inverted_index[word]))
    
    if not game_indices:
        return pd.DataFrame()

    results = df.iloc[list(game_indices)].copy()
    return results

# --- وظيفة التوصية (Recommendation) ---
def get_recommendations(game_id, top_n=5):
    idx = df[df['game_id'] == game_id].index[0]
    # حساب التشابه للعبة المختارة فقط لتوفير الوقت
    sim_scores = cosine_similarity(tfidf_matrix[idx], tfidf_matrix).flatten()
    similar_indices = sim_scores.argsort()[-top_n-1:-1][::-1]
    return df.iloc[similar_indices]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('q')
    results = search_games(query)
    return render_template('index.html', results=results.to_dict(orient='records'), query=query)

@app.route('/game/<int:game_id>')
def game_details(game_id):
    game = df[df['game_id'] == game_id].iloc[0]
    sentiment = sentiment_df[sentiment_df['game_id'] == game_id].iloc[0]
    recommendations = get_recommendations(game_id)
    return render_template('details.html', game=game, sentiment=sentiment, recs=recommendations.to_dict(orient='records'))

if __name__ == '__main__':
    app.run(debug=True)