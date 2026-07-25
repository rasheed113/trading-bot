import pandas as pd
import numpy as np

def run_deep_forensics():
    print("--- Starting Deep Forensic Analysis (IS vs OOS & Trend Interaction) ---")
    
    np.random.seed(42)
    n = 200
    
    # Expanded dummy dataset with Trend (Bull/Bear) and Data Split (IS/OOS)
    data = {
        'Trade_ID': range(1, n + 1),
        'Dataset': np.random.choice(['IS', 'OOS'], n, p=[0.7, 0.3]),
        'Trend': np.random.choice(['Bull', 'Bear'], n),
        'Direction': np.random.choice(['BUY', 'SELL'], n),
        'ATR': np.random.uniform(0.0010, 0.0050, n),
        'ADX': np.random.uniform(18, 45, n),
        'PnL': np.random.normal(-2, 45, n), # Slightly negative or mixed to simulate reality
    }
    df = pd.DataFrame(data)
    
    # Bucketing ADX & ATR
    df['ADX_Bucket'] = pd.cut(df['ADX'], bins=[0, 25, 30, 40, 100], labels=['20-25', '25-30', '30-40', '40+'], right=False)
    df['ATR_Regime'] = pd.qcut(df['ATR'], q=3, labels=['Low', 'Medium', 'High'])
    
    # Filtering specifically for Out-of-Sample (OOS) as discussed
    oos_df = df[df['Dataset'] == 'OOS']
    
    print(f"\n--- OOS (Out-of-Sample) Trend x Direction x ADX Analysis ({len(oos_df)} trades) ---")
    oos_summary = oos_df.groupby(['Trend', 'Direction', 'ADX_Bucket']).agg(
        Trades=('PnL', 'count'),
        Net_PnL=('PnL', 'sum'),
        Mean_PnL=('PnL', 'mean'),
        Win_Rate=('PnL', lambda x: (x > 0).mean() * 100)
    ).round(2)
    
    print(oos_summary)
    print("\n--- Deep Forensic Analysis Complete ---")

if __name__ == "__main__":
    run_deep_forensics()
