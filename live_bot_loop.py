import time
import requests
from indicators import TechnicalIndicators

SYMBOL = "BTCUSDT"
URL = f"https://testnet.binance.vision/api/v3/klines?symbol={SYMBOL}&interval=1m&limit=30"

print(f"=== Starting Live Trading Bot with ASCII Chart for {SYMBOL} ===")
print("Press Ctrl+C to stop at any time.\n")

def print_ascii_chart(prices):
    """ٹرمینل پر قیمتوں کا سادہ گراف بناتا ہے"""
    min_p = min(prices)
    max_p = max(prices)
    span = max_p - min_p if max_p != min_p else 1
    chart_height = 8
    
    print("   --- Live Price Chart ---")
    for i in range(chart_height, -1, -1):
        line_val = min_p + (span * i / chart_height)
        row_str = f"{line_val:8.2f} |"
        for p in prices:
            # کینڈل کی پوزیشن کے حساب سے ڈاٹ لگائیں
            normalized = (p - min_p) / span * chart_height
            if abs(normalized - i) < 0.5:
                row_str += " *"
            else:
                row_str += "  "
        print(row_str)
    print("           " + "-" * (len(prices) * 2))
    print()

try:
    while True:
        response = requests.get(URL)
        if response.status_code == 200:
            data = response.json()
            closes = [float(candle[4]) for candle in data]
            
            current_price = closes[-1]
            rsi = TechnicalIndicators.calculate_rsi(closes, period=14)
            bb = TechnicalIndicators.calculate_bollinger_bands(closes, period=20)
            
            print(f"\nTime: {time.strftime('%H:%M:%S')} | Price: ${current_price} | RSI: {rsi}")
            print(f"   -> BB Upper: ${bb['upper']} | Middle: ${bb['middle']} | Lower: ${bb['lower']}")
            
            # چارٹ پرنٹ کریں
            print_ascii_chart(closes)
            
            # اسٹریٹجی سگنل
            if current_price <= bb['lower'] and rsi < 30:
                print("   [SIGNAL] 🟢 BUY! Price is near or below lower Bollinger Band and RSI is oversold.")
            elif current_price >= bb['upper'] and rsi > 70:
                print("   [SIGNAL] 🔴 SELL! Price is near or above upper Bollinger Band and RSI is overbought.")
            else:
                print("   [MARKET] Neutral / Waiting for setup...")
            print("=" * 60)
        else:
            print("[ERROR] Failed to fetch data from Binance.")
            
        time.sleep(15)

except KeyboardInterrupt:
    print("\nBot stopped by user.")
