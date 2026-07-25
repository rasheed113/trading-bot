import numpy as np
import pandas as pd
import os

class StrategyValidatorV2_3:
    def __init__(self, data_source):
        """
        data_source can be a path to a CSV file or an already loaded pd.DataFrame 
        containing ['Open', 'High', 'Low', 'Close', 'Volume'].
        """
        if isinstance(data_source, str) and os.path.exists(data_source):
            self.df = pd.read_csv(data_source)
            if 'Datetime' in self.df.columns:
                self.df['Datetime'] = pd.to_datetime(self.df['Datetime'])
                self.df.set_index('Datetime', inplace=True)
        elif isinstance(data_source, pd.DataFrame):
            self.df = data_source.copy()
        else:
            raise ValueError("Invalid data source provided to StrategyValidatorV2_3.")

    def calculate_indicators(self):
        df = self.df
        
        # 1. Moving Averages
        df['EMA200'] = df['Close'].ewm(span=200, adjust=False).mean()
        df['EMA20'] = df['Close'].ewm(span=20, adjust=False).mean()
        df['EMA50'] = df['Close'].ewm(span=50, adjust=False).mean()

        # 2. True Range & ATR
        df['Prev_Close'] = df['Close'].shift(1)
        df['TR'] = np.maximum(
            df['High'] - df['Low'],
            np.maximum(
                abs(df['High'] - df['Prev_Close']),
                abs(df['Low'] - df['Prev_Close'])
            )
        )
        df['ATR'] = df['TR'].rolling(window=14).mean()
        df['ATR_Pct'] = df['ATR'] / df['Close']
        df['ATR_Regime'] = pd.qcut(df['ATR_Pct'].rank(method='first'), q=[0, 0.33, 0.66, 1.0], labels=['Low', 'Medium', 'High'])
        
        atr_med = df['ATR_Pct'].median()
        atr_high = df['ATR_Pct'].quantile(0.75)

        # 3. RSI Calculation (14 period)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        df['RSI_Lower'] = np.where(df['ATR_Pct'] < atr_med, 34, np.where(df['ATR_Pct'] < atr_high, 32, 28))
        df['RSI_Upper'] = np.where(df['ATR_Pct'] < atr_med, 66, np.where(df['ATR_Pct'] < atr_high, 68, 72))

        # 4. Real Wilder's ADX Calculation (14 period)
        plus_dm = df['High'].diff()
        minus_dm = df['Low'].diff()
        plus_dm = np.where((plus_dm > minus_dm) & (plus_dm > 0), plus_dm, 0.0)
        minus_dm = np.where((minus_dm > plus_dm) & (minus_dm > 0), minus_dm, 0.0)
        
        df['Plus_DM'] = pd.Series(plus_dm, index=df.index)
        df['Minus_DM'] = pd.Series(minus_dm, index=df.index)
        
        tr14 = df['TR'].rolling(window=14).sum()
        plus_di14 = 100 * (df['Plus_DM'].rolling(window=14).sum() / tr14)
        minus_di14 = 100 * (df['Minus_DM'].rolling(window=14).sum() / tr14)
        
        dx = 100 * abs(plus_di14 - minus_di14) / (plus_di14 + minus_di14)
        df['ADX'] = dx.rolling(window=14).mean().fillna(25) # Fallback to 25 if warmup period NaN

        # 5. Trend Classification
        df['Trend'] = np.where(df['Close'] > df['EMA200'], 'Bull', 'Bear')
        
        self.df = df

    def generate_signals(self):
        df = self.df
        
        # Filter Flag columns storage
        df['EMA200_Pass'] = np.where(df['Close'] > df['EMA200'], True, False) # For Long context
        df['EMA_Align_Pass'] = np.where(df['EMA20'] > df['EMA50'], True, False)
        df['ADX_Pass'] = df['ADX'] > 20
        df['RSI_Pass'] = df['RSI'] < df['RSI_Lower']

        cond_long = (
            (df['Close'] > df['EMA200']) &
            (df['EMA20'] > df['EMA50']) &
            (df['ADX'] > 20) &
            (df['RSI'] < df['RSI_Lower'])
        )
        cond_short = (
            (df['Close'] < df['EMA200']) &
            (df['EMA20'] < df['EMA50']) &
            (df['ADX'] > 20) &
            (df['RSI'] > df['RSI_Upper'])
        )

        df['Signal'] = 0
        df.loc[cond_long, 'Signal'] = 1
        df.loc[cond_short, 'Signal'] = -1
        self.df = df

    def backtest_segment_with_forensics(self, sub_df: pd.DataFrame, window_id: str, dataset_type: str, global_trade_counter: int):
        trade_logs = []
        in_position = 0
        entry_price = 0
        entry_idx = 0
        sl = 0
        tp = 0
        trade_slice = []

        for i in range(1, len(sub_df)):
            row = sub_df.iloc[i]
            prev_row = sub_df.iloc[i - 1]

            if in_position == 0:
                if prev_row['Signal'] == 1 or prev_row['Signal'] == -1:
                    in_position = 1 if prev_row['Signal'] == 1 else -1
                    entry_price = row['Open']
                    entry_idx = i
                    
                    if in_position == 1:
                        sl = entry_price - (2 * row['ATR'])
                        tp = entry_price + (4 * row['ATR'])
                        t_type = 'BUY'
                    else:
                        sl = entry_price + (2 * row['ATR'])
                        tp = entry_price - (4 * row['ATR'])
                        t_type = 'SELL'
                    
                    trade_slice = [entry_price] # track price path for MAE/MFE
                    
                    context = {
                        'Trade_ID': f"TRD_{global_trade_counter:06d}",
                        'Window': window_id,
                        'Dataset': dataset_type,
                        'Type': t_type,
                        'Entry_Time': str(sub_df.index[i]),
                        'Entry_Price': entry_price,
                        'ATR_Regime': prev_row['ATR_Regime'],
                        'ADX': round(prev_row['ADX'], 2),
                        'Trend': prev_row['Trend'],
                        'RSI': round(prev_row['RSI'], 2),
                        'ATR': round(prev_row['ATR'], 4),
                        'EMA200_Pass': bool(prev_row['EMA200_Pass']),
                        'ADX_Pass': bool(prev_row['ADX_Pass']),
                        'RSI_Pass': bool(prev_row['RSI_Pass'])
                    }
                    global_trade_counter += 1
            else:
                trade_slice.append(row['Close'])
                bars_held = i - entry_idx
                exit_reason = None
                pnl = 0

                if in_position == 1:
                    if row['Low'] <= sl:
                        pnl = sl - entry_price
                        exit_reason = 'SL'
                    elif row['High'] >= tp:
                        pnl = tp - entry_price
                        exit_reason = 'TP'
                elif in_position == -1:
                    if row['High'] >= sl:
                        pnl = entry_price - sl
                        exit_reason = 'SL'
                    elif row['Low'] <= tp:
                        pnl = entry_price - tp
                        exit_reason = 'TP'

                if exit_reason or bars_held >= len(sub_df) - entry_idx - 1:
                    if not exit_reason:
                        # Force close at end of segment if not hit
                        pnl = (sub_df.iloc[i]['Close'] - entry_price) if in_position == 1 else (entry_price - sub_df.iloc[i]['Close'])
                        exit_reason = 'TIMEOUT'

                    # Calculate MAE & MFE
                    if in_position == 1:
                        mfe = max(trade_slice) - entry_price
                        mae = min(trade_slice) - entry_price
                    else:
                        mfe = entry_price - min(trade_slice)
                        mae = entry_price - max(trade_slice)

                    context['Exit_Time'] = str(sub_df.index[i])
                    context['Exit_Reason'] = exit_reason
                    context['PnL'] = round(pnl, 2)
                    context['Bars_Held'] = bars_held
                    context['MFE'] = round(mfe, 4)
                    context['MAE'] = round(mae, 4)
                    
                    trade_logs.append(context)
                    in_position = 0

        return trade_logs, global_trade_counter

    def run_production_forensics(self, window_size=1000, step_size=300):
        self.calculate_indicators()
        self.generate_signals()
        
        df = self.df
        total_len = len(df)
        all_trades = []
        
        start_idx = 0
        window_count = 1
        global_trade_counter = 1
        
        print(f"\n--- Running Production-Grade Forensic Engine (Total Bars: {total_len}) ---")
        
        while start_idx + window_size <= total_len:
            window_df = df.iloc[start_idx : start_idx + window_size]
            split_idx = int(len(window_df) * 0.70)
            
            is_df = window_df.iloc[:split_idx]
            oos_df = window_df.iloc[split_idx:]
            
            w_id = f"W{window_count}"
            is_trades, global_trade_counter = self.backtest_segment_with_forensics(is_df, w_id, 'IS', global_trade_counter)
            oos_trades, global_trade_counter = self.backtest_segment_with_forensics(oos_df, w_id, 'OOS', global_trade_counter)
            
            all_trades.extend(is_trades)
            all_trades.extend(oos_trades)
            
            start_idx += step_size
            window_count += 1

        if not all_trades:
            print("No trades generated for forensic export.")
            return

        trades_df = pd.DataFrame(all_trades)

        # Equity Curve and Running Drawdown Attribution
        trades_df['Cumulative_PnL'] = trades_df['PnL'].cumsum()
        trades_df['Peak'] = trades_df['Cumulative_PnL'].cummax()
        trades_df['Running_Drawdown'] = trades_df['Peak'] - trades_df['Cumulative_PnL']

        # Export to CSV
        trades_df.to_csv('forensic_trades.csv', index=False)
        print("\n[SUCCESS] Saved detailed trade-level log to 'forensic_trades.csv'")

        # Generate Summary Reports
        print("\n==================================================")
        print("PRODUCTION FORENSIC SUMMARY REPORT")
        print("==================================================\n")
        
        print("1. Directional Breakdown:")
        print(trades_df.groupby('Type').agg(
            Trades=('PnL', 'count'),
            Win_Rate=('PnL', lambda x: f"{(x > 0).mean() * 100:.2f}%"),
            Net_PnL=('PnL', 'sum'),
            Avg_MAE=('MAE', 'mean'),
            Avg_MFE=('MFE', 'mean')
        ))

        print("\n2. Exit Reason & MAE/MFE Audit:")
        print(trades_df.groupby('Exit_Reason').agg(
            Count=('PnL', 'count'),
            Avg_PnL=('PnL', 'mean'),
            Avg_MAE=('MAE', 'mean'),
            Avg_MFE=('MFE', 'mean')
        ))

        print("\n3. ATR Regime Performance:")
        print(trades_df.groupby('ATR_Regime').agg(
            Trades=('PnL', 'count'),
            Win_Rate=('PnL', lambda x: f"{(x > 0).mean() * 100:.2f}%"),
            Net_PnL=('PnL', 'sum')
        ))

        summary_stats = pd.DataFrame({
            'Metric': ['Total Trades', 'Win Rate (%)', 'Net PnL', 'Max Running Drawdown', 'Avg MAE', 'Avg MFE'],
            'Value': [
                len(trades_df),
                round((trades_df['PnL'] > 0).mean() * 100, 2),
                round(trades_df['PnL'].sum(), 2),
                round(trades_df['Running_Drawdown'].max(), 2),
                round(trades_df['MAE'].mean(), 2),
                round(trades_df['MFE'].mean(), 2)
            ]
        })
        summary_stats.to_csv('forensic_summary.csv', index=False)
        print("\n[SUCCESS] Saved summary metrics to 'forensic_summary.csv'")
        print(summary_stats.to_string(index=False))

if __name__ == '__main__':
    # Fallback generator if real CSV is not provided yet. 
    # To use your real data, pass the path: StrategyValidatorV2_3('your_real_data.csv')
    dates = pd.date_range(start='2023-01-01', periods=3000, freq='h')
    np.random.seed(42)
    close_prices = 100 + np.cumsum(np.random.randn(3000) * 0.4)
    df_dummy = pd.DataFrame({
        'Open': close_prices + np.random.randn(3000) * 0.1,
        'High': close_prices + abs(np.random.randn(3000) * 0.3),
        'Low': close_prices - abs(np.random.randn(3000) * 0.3),
        'Close': close_prices,
        'Volume': np.random.randint(1000, 5000, 3000)
    }, index=dates)

    validator = StrategyValidatorV2_3(df_dummy)
    validator.run_production_forensics(window_size=1000, step_size=300)
