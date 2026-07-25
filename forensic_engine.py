import pandas as pd
import numpy as np

def classify_trades(df: pd.DataFrame) -> pd.DataFrame:
    print("--- Starting Forensic Classification ---")
    
    # 1. ATR Classification (Low, Medium, High)
    df['ATR_Regime'] = pd.qcut(df['ATR'], q=3, labels=['Low', 'Medium', 'High'])
    
    # 2. ADX Bucketing (20-25, 25-30, 30-40, 40+)
    bins = [0, 25, 30, 40, 100]
    labels = ['20-25', '25-30', '30-40', '40+']
    df['ADX_Bucket'] = pd.cut(df['ADX'], bins=bins, labels=labels, right=False)
    
    # 3. MFE/MAE Efficiency (MFE / |MAE|)
    # Adding a small constant to avoid division by zero
    df['Efficiency_Ratio'] = df['MFE'] / (df['MAE'].abs() + 0.0001)
    
    print("[PASS] Added ATR_Regime, ADX_Bucket, and Efficiency_Ratio.")
    return df

def generate_pivot_summaries(df: pd.DataFrame):
    print("\n--- Generating Pivot Summaries ---")
    
    # Summary 1: Direction x ATR Regime
    summary_atr = df.groupby(['Direction', 'ATR_Regime']).agg(
        Trades=('PnL', 'count'),
        Net_PnL=('PnL', 'sum'),
        Mean_PnL=('PnL', 'mean'),
        Win_Rate=('PnL', lambda x: (x > 0).mean() * 100)
    ).round(2)
    print("\n1. Direction x ATR Regime:")
    print(summary_atr)
    
    # Summary 2: Direction x ADX Bucket
    summary_adx = df.groupby(['Direction', 'ADX_Bucket']).agg(
        Trades=('PnL', 'count'),
        Net_PnL=('PnL', 'sum'),
        Mean_PnL=('PnL', 'mean'),
        Win_Rate=('PnL', lambda x: (x > 0).mean() * 100)
    ).round(2)
    print("\n2. Direction x ADX Bucket:")
    print(summary_adx)
    
    print("\n--- Forensic Summaries Complete ---")

if __name__ == "__main__":
    # Dummy trade data for testing
    np.random.seed(42)
    data = {
        'Trade_ID': range(1, 101),
        'Direction': np.random.choice(['BUY', 'SELL'], 100),
        'ATR': np.random.uniform(0.0010, 0.0050, 100),
        'ADX': np.random.uniform(15, 45, 100),
        'PnL': np.random.normal(0, 50, 100), # Mean 0, Std 50
        'MFE': np.random.uniform(10, 100, 100),
        'MAE': np.random.uniform(-100, -10, 100)
    }
    trades_df = pd.DataFrame(data)
    
    classified_df = classify_trades(trades_df)
    generate_pivot_summaries(classified_df)
