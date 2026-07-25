import time
import random
from config_loader import load_config
from strategy import StrategyEngine
from risk import RiskEngine
from execution import PaperExecutionEngine
from position_manager import PositionManager
from dashboard import TerminalDashboard
from logger import setup_logger

logger = setup_logger("MainLoop")

def run_simulation_loop():
    settings = load_config()
    if not settings:
        return

    strategy = StrategyEngine()
    risk = RiskEngine(
        max_daily_loss_pct=settings['risk']['max_daily_loss_pct'],
        max_trade_risk_pct=settings['risk']['max_trade_risk_pct']
    )
    executor = PaperExecutionEngine()
    position_manager = PositionManager()
    dash = TerminalDashboard(bot_name=settings.get('bot_name', 'GoldBot'))

    account_balance = 10000.0
    bar_index = 0
    daily_pnl = 0.0

    # Base price setup for simulation
    prices = []
    for _ in range(250):
        base = 2700 + random.uniform(-5, 5)
        prices.append({"open": base, "high": base+random.uniform(0,5), "low": base-random.uniform(0,5), "close": base})

    try:
        while True:
            bar_index += 1
            # 1. Simulate new live price movement
            last_price = prices[-1]["close"]
            price_change = random.uniform(-3.0, 3.0)
            new_price = round(last_price + price_change, 2)
            close_prices = [c["close"] for c in prices]
            prices.append({"open": last_price, "high": new_price + random.uniform(0,2), "low": new_price - random.uniform(0,2), "close": new_price})
            if len(prices) > 50:
                prices.pop(0)  # Maintain recent history

            # 2. Analyze Strategy Signal
            signal = strategy.analyze(prices, bar_index)
            with open("debug_signal.log", "a") as f:
                f.write(str(signal) + "\n")

            # 3. Process Risk & Trade Execution
            if signal['action'] != 'HOLD':
                trade_proposal = risk.evaluate_trade(
                    signal=signal,
                    account_balance=account_balance,
                    current_daily_loss_pct=0.0,
                    open_trades_count=len(position_manager.open_positions)
                )
                if trade_proposal['approved']:
                    executor.execute_order(trade_proposal)
                    position_manager.add_position(trade_proposal, prices[-1])

            # 4. Prepare Dashboard Data
            rsi_val = strategy.analyze(prices, bar_index).get('rsi', 50.0)
            bb_vals = strategy.analyze(prices, bar_index)
            
            # Simple Math for BB preview
            from indicators import TechnicalIndicators
            bb = TechnicalIndicators.calculate_bollinger_bands(close_prices)

            daily_pnl += position_manager.update_positions(prices[-1])
            market_data = {
                "price": new_price,
                "rsi": TechnicalIndicators.calculate_rsi(close_prices),
                "bb_lower": bb['lower'],
                "bb_upper": bb['upper']
            }

            account_data = {
                "balance": account_balance,
                "equity": account_balance + daily_pnl,
                "daily_pnl": daily_pnl
            }

            # 5. Render Live Dashboard
            dash.render(account_data, market_data, position_manager.open_positions)

            # Wait 3 seconds before next candle tick
            time.sleep(3)

    except KeyboardInterrupt:
        print("\n\n [!] Simulation stopped by user. Goodbye!")

if __name__ == "__main__":
    run_simulation_loop()
