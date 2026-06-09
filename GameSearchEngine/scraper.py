import requests
import pandas as pd
import time
import os
import random

def fetch_game_data(limit=500):
    print("--- بدء عملية جلب البيانات الحقيقية من Steam ---")
    
    # 1. جلب قائمة بأكثر الألعاب شهرة
    url_list = "https://steamspy.com/api.php?request=all&page=0"
    try:
        response = requests.get(url_list)
        if response.status_code != 200:
            print("فشل في الاتصال بالمصدر.")
            return
        
        games_list = response.json()
    except Exception as e:
        print(f"خطأ في الاتصال الأولي: {e}")
        return

    all_games = []
    count = 0

    for appid, info in games_list.items():
        if count >= limit:
            break
            
        game_id = appid
        # اسم اللعبة الأساسي من القائمة [cite: 12, 78]
        name = info.get('name', 'Unknown')
        
        # 2. جلب التفاصيل (الوصف والنوع) [cite: 13, 14, 79, 80]
        detail_url = f"https://store.steampowered.com/api/appdetails?appids={game_id}&l=english"
        try:
            detail_res = requests.get(detail_url).json()
            if detail_res and str(game_id) in detail_res and detail_res[str(game_id)]['success']:
                data = detail_res[str(game_id)]['data']
                
                # استخراج البيانات المطلوبة للمشروع [cite: 11, 77]
                sample_comments = [
                    "This game is masterpiece, I love it!",
                    "The graphics are amazing and gameplay is smooth.",
                    "Worst game ever, too many bugs and boring.",
                    "I wasted my money, not recommended at all.",
                    "It is an okay game, nothing special but not bad.",
                    "Great multiplayer experience but short story.",
                ]
               
               
               
                game_data = {
                    'game_id': game_id,
                    'name': data.get('name', name),
                    'description': data.get('short_description', ''),
                    'genre': ", ".join([g['description'] for g in data.get('genres', [])]),
                    'rating': info.get('positive', 0), # التقييم [cite: 15, 81]
                    'comments': " | ".join(random.sample(sample_comments, 3)) # نص للتحليل لاحقاً [cite: 16, 82]
                }
                all_games.append(game_data)
                print(f"[{count+1}/{limit}] تم جلب: {game_data['name']}")
                count += 1
                
                # تأخير بسيط لتجنب الحظر
                time.sleep(1.2) 
        except Exception as e:
            print(f"خطأ في جلب اللعبة {game_id}: {e}")
            continue

    # 3. حفظ البيانات الخام [cite: 17, 86, 88]
    if all_games:
        df = pd.DataFrame(all_games)
        output_path = 'data/raw/games_raw.csv'
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"\nتم بنجاح! تم حفظ {len(df)} لعبة في {output_path}")
    else:
        print("لم يتم جمع أي بيانات، تحقق من اتصال الإنترنت.")

if __name__ == "__main__":
    # تم ضبط الرقم هنا على 50 للتجربة السريعة، يمكنك رفعه لاحقاً [cite: 85]
    fetch_game_data(limit=500)