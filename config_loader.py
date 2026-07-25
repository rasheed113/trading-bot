import yaml
import os

def load_config(file_path="config/settings.yaml"):
    """
    YAML configuration file ko load aur validate karta hai.
    """
    if not os.path.exists(file_path):
        print(f"[ERROR] Configuration file nahi mili: {file_path}")
        return None

    try:
        with open(file_path, "r") as file:
            config = yaml.safe_load(file)
            print("[SUCCESS] Settings successfully load ho gayi hain!")
            return config
    except Exception as e:
        print(f"[ERROR] File read karne me masla aaya: {e}")
        return None

# Simple testing code
if __name__ == "__main__":
    settings = load_config()
    if settings:
        print(f"Bot Name: {settings['bot_name']}")
        print(f"Trading Symbol: {settings['trading']['symbol']}")
        print(f"Max Daily Loss: {settings['risk']['max_daily_loss_pct']}%")
