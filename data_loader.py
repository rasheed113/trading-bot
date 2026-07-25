import os
import csv
import random
from logger import setup_logger

logger = setup_logger("DataLoader")

class DataLoader:
    @staticmethod
    def load_ohlcv(filename="xauusd_data.csv", symbol="GC=F", period="60d", interval="15m") -> list:
        # 1. Local CSV Check
        if os.path.exists(filename):
            logger.info(f"Loading candles from local CSV: '{filename}'...")
            try:
                candles = []
                with open(filename, 'r') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        clean_row = {k.strip().lower(): v for k, v in row.items()}
                        candles.append({
                            'open': float(clean_row.get('open', clean_row.get('close'))),
                            'high': float(clean_row.get('high', clean_row.get('close'))),
                            'low': float(clean_row.get('low', clean_row.get('close'))),
                            'close': float(clean_row['close']),
                            'volume': float(clean_row.get('volume', 0.0))
                        })
                logger.info(f"Successfully loaded {len(candles)} candles from CSV.")
                return candles
            except Exception as e:
                logger.error(f"Failed to parse CSV '{filename}': {e}")

        # 2. Try Yahoo Finance Download
        logger.info(f"Attempting download for {symbol} via Yahoo Finance...")
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if not df.empty:
                candles = []
                for _, row in df.iterrows():
                    candles.append({
                        'open': float(row['Open']),
                        'high': float(row['High']),
                        'low': float(row['Low']),
                        'close': float(row['Close']),
                        'volume': float(row['Volume'])
                    })
                logger.info(f"Successfully downloaded {len(candles)} candles from Yahoo Finance.")
                return candles
        except Exception as e:
            logger.warning(f"Yahoo Finance fetch failed ({e}). Proceeding to realistic market simulator...")

        # 3. Fallback: Generate Synthetic Historical Gold Simulation
        logger.info("Generating realistic synthetic XAUUSD historical dataset (1200 candles)...")
        random.seed(42)
        price = 2700.0
        candles = []
        for i in range(1200):
            dt = random.normalvariate(0, 1.5)
            trend = 0.25 if (i // 100) % 2 == 0 else -0.25
            open_p = price
            close_p = round(open_p + dt + trend, 2)
            high_p = round(max(open_p, close_p) + abs(random.normalvariate(0.8, 0.4)), 2)
            low_p = round(min(open_p, close_p) - abs(random.normalvariate(0.8, 0.4)), 2)
            volume = round(random.uniform(100, 1500), 2)
            price = close_p

            candles.append({
                'open': open_p,
                'high': high_p,
                'low': low_p,
                'close': close_p,
                'volume': volume
            })
        return candles
