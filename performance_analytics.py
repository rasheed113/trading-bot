import csv
import os
from datetime import datetime
from logger import setup_logger

logger = setup_logger("PerformanceAnalytics")

class TradeLogger:
    current_csv = None

    @classmethod
    def reset(cls):
        """Resets the logger filename so the next backtest run creates a fresh CSV."""
        cls.current_csv = None

    @classmethod
    def get_csv_filename(cls) -> str:
        if cls.current_csv is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            cls.current_csv = f"trade_log_{ts}.csv"
        return cls.current_csv

    @classmethod
    def init_csv(cls, new_run: bool = True):
        if new_run:
            cls.reset()
            
        filename = cls.get_csv_filename()
        headers = [
            "trade_id", "entry_time", "exit_time", "action", 
            "entry_price", "exit_price", "pnl", "exit_reason",
            "atr", "rsi", "ema20", "ema50", "ema200", "adx", 
            "session"
        ]
        with open(filename, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
        logger.info(f"Initialized Trade Log CSV: '{filename}'")

    @classmethod
    def log_trade(cls, trade_data: dict):
        filename = cls.get_csv_filename()
        if not os.path.exists(filename):
            cls.init_csv(new_run=False)

        row = [
            trade_data.get("trade_id", 0),
            trade_data.get("entry_time", "N/A"),
            trade_data.get("exit_time", "N/A"),
            trade_data.get("action", "N/A"),
            trade_data.get("entry_price", 0.0),
            trade_data.get("exit_price", 0.0),
            trade_data.get("pnl", 0.0),
            trade_data.get("exit_reason", "N/A"),
            trade_data.get("atr", 0.0),
            trade_data.get("rsi", 0.0),
            trade_data.get("ema20", 0.0),
            trade_data.get("ema50", 0.0),
            trade_data.get("ema200", 0.0),
            trade_data.get("adx", 0.0),
            trade_data.get("session", "N/A")
        ]

        with open(filename, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)
        logger.info(f"Logged Trade #{row[0]} | {row[3]} | PnL: ${row[6]} | Exit: {row[7]}")
