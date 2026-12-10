from database.database_manager import init_db, save_candles, DB_NAME
import yfinance as yf
import pandas as pd
import sqlite3

init_db

stock = yf.download("PKN.WA", period="2d", interval="15m")
if isinstance(stock.columns, pd.MultiIndex):
    stock.columns = stock.columns.get_level_values(0)
        
df = stock.copy()
save_candles("PKN.WA", "15m", df)

conn = sqlite3.connect(DB_NAME)
df = pd.read_sql_query(''' SELECT COUNT(*) FROM candle_chart''', conn)
print(df)
conn.close()

save_candles("PKN.WA", "15m", df)

