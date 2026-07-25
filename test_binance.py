import time
import hmac
import hashlib
import requests

api_key = "IvqIPwpFZjVPmOtIJI1nxAS6vvAoN95V4bNRX0rb8JON1EFET0Uoni6yI5Vbzy20"
api_secret = "yd01Ibk4EVavYK7oxcGNstCvcX4t35ea7AwP6AuG32Si7cLQkSHAiXY3tDvCzPP"

url = "https://testnet.binance.vision/api/v3/account"
timestamp = int(time.time() * 1000)
query_string = f"timestamp={timestamp}"

signature = hmac.new(
    api_secret.encode('utf-8'),
    query_string.encode('utf-8'),
    hashlib.sha256
).hexdigest()

headers = {'X-MBX-APIKEY': api_key}
full_url = f"{url}?{query_string}&signature={signature}"

try:
    response = requests.get(full_url, headers=headers)
    data = response.json()
    if response.status_code == 200:
        print("[SUCCESS] Connected to Binance Testnet successfully!")
        print(f"Account Can Trade: {data.get('canTrade')}")
    else:
        print(f"[ERROR] Binance Response: {data}")
except Exception as e:
    print(f"[ERROR] Connection failed: {e}")
