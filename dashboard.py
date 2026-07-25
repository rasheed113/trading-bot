import os
import time
from logger import setup_logger

logger = setup_logger("Dashboard")

class TerminalDashboard:
    def __init__(self, bot_name="GoldTradingBot"):
        self.bot_name = bot_name

    def clear_screen(self):
        os.system('clear' if os.name != 'nt' else 'cls')

    def render(self, account_data: dict, market_data: dict, active_positions: list):
        """
        Terminal par clean formatted dashboard display karta hai.
        """
        self.clear_screen()
        
        print("=" * 55)
        print(f"      🤖 {self.bot_name.upper()} - SIMULATION DASHBOARD 🤖")
        print("=" * 55)
        
        # 1. Account Summary
        print("\n 💳 ACCOUNT SUMMARY:")
        print(f"   • Balance:     ${account_data.get('balance', 0.0):,.2f}")
        print(f"   • Equity:      ${account_data.get('equity', 0.0):,.2f}")
        print(f"   • Daily PnL:   ${account_data.get('daily_pnl', 0.0):,.2f}")

        # 2. Market Status
        print("\n 📈 MARKET & INDICATORS (XAUUSD M15):")
        print(f"   • Current Price: ${market_data.get('price', 0.0):,.2f}")
        print(f"   • RSI (14):      {market_data.get('rsi', 0.0)}")
        print(f"   • BB Band:       L: ${market_data.get('bb_lower', 0.0)} | U: ${market_data.get('bb_upper', 0.0)}")

        # 3. Active Trades Table
        print("\n ⚡ ACTIVE POSITIONS:")
        print("-" * 55)
        if not active_positions:
            print("   No active open trades.")
        else:
            print(f"   {'TYPE':<6} {'LOT':<6} {'ENTRY':<10} {'SL':<10} {'TP':<10}")
            print("   " + "-" * 51)
            for pos in active_positions:
                print(f"   {pos['type']:<6} {pos['lot_size']:<6} ${pos['entry_price']:<9.2f} ${pos['stop_loss']:<9.2f} ${pos['take_profit']:<9.2f}")
        print("-" * 55)
        print(" [Press Ctrl+C to stop simulation]\n")

# Quick Test Code
if __name__ == "__main__":
    dash = TerminalDashboard()
    
    mock_account = {"balance": 10000.0, "equity": 10050.0, "daily_pnl": 50.0}
    mock_market = {"price": 2692.0, "rsi": 38.3, "bb_lower": 2693.01, "bb_upper": 2718.89}
    mock_positions = [
        {"action": "BUY", "lot_size": 0.2, "entry_price": 2692.0, "stop_loss": 2687.0, "take_profit": 2702.0}
    ]

    dash.render(mock_account, mock_market, mock_positions)
