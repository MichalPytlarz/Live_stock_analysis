import time
import pandas as pd
import sys
import os
import yfinance as yf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database_manager import init_db, save_candles, get_last_candles
from analysis.benchmark import get_sector_info
from config import COMPANIES, INTERVALS, TICKERS

BENCHMARKI = list(get_sector_info(t)[0] for t in COMPANIES)

def download_and_save(tickery, interwal, okres):
    if not tickery:
        return

    try:
        df = yf.download(tickery, period=okres, interval = interwal, group_by="ticker", progress=False)
    except Exception as e:
        print(f"Wystapil blad pobierania {interwal}")
        return

    for ticker in tickery:
            try:
                dane = df[ticker]
                dane = dane.dropna(how="all")
                if dane.empty:
                    print(f"{ticker} Brak danych")
                    continue
                save_candles(ticker, interwal, dane)

            except Exception as e:
                    print(f"{ticker}: Wystapil blad {e}")


def process_prices():
    for interwal, okres in INTERVALS.items():

        tickery = (TICKERS + BENCHMARKI) if interwal == "1h" else TICKERS
        ostatnie = get_last_candles(interwal)
        nowe = [t for t in tickery if not t in ostatnie]
        znane =[t for t in tickery if t in ostatnie]

        download_and_save(nowe, interwal, okres)

        if znane:
            przerwa = time.time() - max(ostatnie.values())
            krotki = "5d" if przerwa < 3 * 86400 else okres
            download_and_save(znane, interwal, krotki)


if __name__ == "__main__":
    while True:
        init_db()
        process_prices()
        print("Usypianie na 5 minut ...")
        time.sleep(300) 

     




