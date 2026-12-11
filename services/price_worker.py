import time
import pandas as pd
import sys
import os
import yfinance as yf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database_manager import init_db, save_candles
from analysis.benchmark import get_sector_info
from config import COMPANIES, INTERVALS, TICKERS


def process_prices():

    for interwal, okres in INTERVALS.items():
        df = yf.download(TICKERS, period=okres, interval = interwal, group_by="ticker", progress=False)

        for ticker in TICKERS:
            try:
                dane = df[ticker]
                dane = dane.dropna(how="all")
                if dane.empty:
                    print(f"{ticker} Brak danych")
                    continue
                save_candles(ticker, interwal, dane)

            except Exception as e:
                    print(f"{ticker}: Wystapil blad {e}")
                    



if __name__ == "__main__":
    while True:
        init_db()
        process_prices()
        time.sleep(900) # fetch co 15 minut, bo tak jest aktualizowane yf

     




