import time
import pandas as pd
import sys
import os
from gnews import GNews
from transformers import pipeline, BertForSequenceClassification, BertTokenizer
from deep_translator import GoogleTranslator
from deep_translator.exceptions import TooManyRequests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database_manager import init_db, save_sentiment_results

init_db()
translator = GoogleTranslator(source='pl', target='en')
google_news = GNews(language='pl', country='PL', period='1d', max_results=10)

# Load the FinBERT model
MODEL_NAME = "yiyanghkust/finbert-tone"
translation_cache = {}
score_map = {'Positive': 1.0, 'Negative': -1.0, 'Neutral': 0.0}

model = BertForSequenceClassification.from_pretrained(MODEL_NAME)
tokenizer = BertTokenizer.from_pretrained(MODEL_NAME)
print("Ładowanie modelu FinBERT NLP...")
nlp_pipe = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)

SEP = " ||| "

def translate_many(texts):
    """Translate a list of headlines in a single request to avoid request translation limits"""
    translated = translator.translate(SEP.join(texts))
    parts = [p.strip() for p in translated.split("|||")]
    if len(parts) == len(texts):
        return parts
    out = []
    for t in texts:
        out.append(translator.translate(t))
        time.sleep(1)
    return out



def process_all_companies():
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'companies.csv')
    df_companies = pd.read_csv(csv_path)

    for _, row in df_companies.iterrows():
        ticker = row['ticker']
        name = row['name']
        
        print(f"Analizowanie: {name} ({ticker})...")
        
        try:
            # Fetch news
            news = google_news.get_news(f'{name} akcje giełda')
            if not news:
                print(f"Brak newsów dla {name}")
                continue  

            headlines_pl = list(dict.fromkeys(item["title"] for item in news))
            new_headlines = [h for h in headlines_pl if h not in translation_cache]

            if new_headlines:
                texts_en = translate_many(new_headlines)
                results = nlp_pipe(texts_en)
                for h, r in zip(new_headlines, results):
                    translation_cache[h] = (r["label"], r["score"])

            processed_data = [(h, translation_cache[h][0]) for h in new_headlines]
            scores = [score_map[translation_cache[h][0]] * translation_cache[h][1] for h in headlines_pl]

            avg_score = sum(scores) / len(scores) if scores else 0
            save_sentiment_results(ticker, avg_score, len(processed_data), processed_data)
            print(f"Zapisano: {name} | Score: {avg_score:.2f}")

        except TooManyRequests:
            print("Limit Google Translate, przerywam cykl")
            return
        except Exception as e:
            print(f"Błąd przy {name}: {e}")
            continue
        finally:
            time.sleep(2)

# loop (every 30 minutes)
if __name__ == "__main__":
    while True:
        print(f"\n--- Rozpoczynam cykl analizy: {time.ctime()} ---")
        process_all_companies()
        print("\n--- Cykl zakończony. Zasypiam na 30 minut. ---")
        time.sleep(1800) # 1800 seconds = 30 minutes
