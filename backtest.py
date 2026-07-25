from strategy import StrategyEngine
from risk import RiskEngine
from position_manager import PositionManager
from account_manager import AccountManager
from performance_analytics import TradeLogger
from filters import InstitutionalFilter, QuantitativeIndicators
from data_loader import DataLoader
from logger import setup_logger

logger = setup_logger("Backtester")

class BacktestEngine:
    def __init__(self, initial_balance=10000.0, spread_cost=0.30, slippage=0.10, candle_data=None):
        self.acc = AccountManager(initial_balance=initial_balance)
        self.strategy = StrategyEngine(cooldown_bars=1, use_phase2_filters=True)
        self.pm = PositionManager()
        self.spread_cost = spread_cost
        self.slippage = slippage
        self.candles = candle_data if candle_data is not None else DataLoader.load_ohlcv()
        if not self.candles:
            raise RuntimeError("CRITICAL ERROR: No market data available for BacktestEngine!")

    def run_simulation(self) -> list:
        TradeLogger.init_csv(new_run=True)

        window = 200
        if len(self.candles) <= window:
            logger.warning("Dataset smaller than 200 bars warmup window.")
            return []

        for i in range(window, len(self.candles)):
            candle = self.candles[i]
            slice_data = self.candles[:i+1]

            realized_pnl = self.pm.update_positions(candle)
            if realized_pnl != 0:
                self.acc.apply_realized_pnl(realized_pnl)

            self.acc.update_account(self.pm.open_positions, candle['close'])

            signal = self.strategy.analyze(slice_data, current_bar_idx=i)

            if signal['action'] != 'HOLD' and len(self.pm.open_positions) == 0:
                cost = self.spread_cost + self.slippage
                entry_p = round(candle['close'] + cost if signal['action'] == 'BUY' else candle['close'] - cost, 2)
                signal['entry_price'] = entry_p

                self.pm.add_position(signal, candle)

        return [pos.get('pnl', 0.0) for pos in self.pm.closed_positions]

    def run_silent(self) -> list:
        return self.run_simulation()

    def run(self):
        trades = self.run_simulation()
        print(f"\nSimulation complete. Processed {len(trades)} trades.")

if __name__ == "__main__":
    engine = BacktestEngine()
    engine.run()
