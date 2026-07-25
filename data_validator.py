import pandas as pd
import numpy as np

def validate_data_quality(df: pd.DataFrame) -> pd.DataFrame:
    print("--- Starting Data Quality Validation ---")

    nan_counts = df.isnull().sum()
    if nan_counts.sum() > 0:
        print(f"[WARNING] NaNs detected:\n{nan_counts[nan_counts > 0]}")
        df = df.ffill().dropna()
    else:
        print("[PASS] No NaN values found.")

    if 'timestamp' in df.columns:
        duplicates = df.duplicated(subset=['timestamp']).sum()
        if duplicates > 0:
            print(f"[WARNING] Found {duplicates} duplicate timestamps. Dropping...")
            df = df.drop_duplicates(subset=['timestamp'], keep='first')
        else:
            print("[PASS] No duplicate timestamps.")

    price_cols = ['open', 'high', 'low', 'close']
    for col in price_cols:
        if col in df.columns and (df[col] <= 0).any():
            print(f"[ERROR] Invalid zero or negative prices found in {col}!")

    if 'volume' in df.columns and (df['volume'] < 0).any():
        print("[WARNING] Negative volume detected.")

    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)
        time_diffs = df['timestamp'].diff().dropna()
        gaps = time_diffs[time_diffs > time_diffs.median() * 1.5]
        if len(gaps) > 0:
            print(f"[INFO] Detected {len(gaps)} potential time gaps.")
        else:
            print("[PASS] Time continuity is stable.")

    print("--- Data Quality Validation Complete ---\n")
    return df

if __name__ == "__main__":
    data = {
        'timestamp': pd.date_range(start='2026-01-01', periods=100, freq='h'),
        'open': np.random.uniform(100, 110, 100),
        'high': np.random.uniform(110, 115, 100),
        'low': np.random.uniform(95, 100, 100),
        'close': np.random.uniform(100, 110, 100),
        'volume': np.random.randint(1000, 5000, 100)
    }
    test_df = pd.DataFrame(data)
    clean_df = validate_data_quality(test_df)
