import random
import statistics
from backtest import BacktestEngine
from data_loader import DataLoader
from logger import setup_logger

logger = setup_logger("AdvancedTesting")

class InstitutionalValidator:
    @staticmethod
    def monte_carlo_stress_test(trades_pnl: list, initial_balance=10000.0, runs=500):
        if not trades_pnl:
            print("No trades available for Monte Carlo simulation.")
            return

        final_balances = []
        max_drawdowns = []

        for _ in range(runs):
            sim_trades = trades_pnl.copy()
            random.shuffle(sim_trades)

            # Inject Stress: 15% chance of additional random slippage penalty
            stressed_trades = []
            for pnl in sim_trades:
                if random.random() < 0.15:
                    pnl -= random.uniform(2.0, 6.0)
                stressed_trades.append(pnl)

            balance = initial_balance
            peak = initial_balance
            max_dd = 0.0

            for pnl in stressed_trades:
                balance += pnl
                if balance > peak:
                    peak = balance
                dd = (peak - balance) / peak * 100 if peak > 0 else 0
                if dd > max_dd:
                    max_dd = dd

            final_balances.append(balance)
            max_drawdowns.append(max_dd)

        avg_final = round(statistics.mean(final_balances), 2)
        worst_dd = round(max(max_drawdowns), 2)
        avg_dd = round(statistics.mean(max_drawdowns), 2)
        win_prob = round((sum(1 for b in final_balances if b > initial_balance) / runs) * 100, 2)

        print("\n" + "=" * 60)
        print("   🎲 MONTE CARLO STRESS TEST (SLIPPAGE & SHUFFLE) 🎲   ")
        print("=" * 60)
        print(f" Initial Capital:         ${initial_balance:,.2f}")
        print(f" Expected Mean Balance:   ${avg_final:,.2f}")
        print(f" Probability of Profit:   {win_prob}%")
        print(f" Average Max Drawdown:    {avg_dd}%")
        print(f" Worst Case Drawdown:     {worst_dd}%")
        print("=" * 60 + "\n")

    @staticmethod
    def rolling_walk_forward_test(windows=4):
        logger.info("Executing Rolling Walk-Forward Validation...")
        candles = DataLoader.load_ohlcv()

        if len(candles) < 400:
            print("Insufficient dataset for Rolling Walk-Forward test.")
            return

        window_size = len(candles) // windows
        in_sample_size = int(window_size * 0.70)

        print("\n" + "=" * 60)
        print("   🔄 ROLLING WALK-FORWARD VALIDATION (SLIDING WINDOWS) 🔄   ")
        print("=" * 60)

        total_oos_pnl = 0.0
        passed_windows = 0

        for w in range(windows - 1):
            start_idx = w * window_size
            mid_idx = start_idx + in_sample_size
            end_idx = start_idx + window_size

            in_sample = candles[start_idx:mid_idx]
            out_sample = candles[mid_idx:end_idx]

            bt_in = BacktestEngine(candle_data=in_sample)
            trades_in = bt_in.run_simulation()

            bt_out = BacktestEngine(candle_data=out_sample)
            trades_out = bt_out.run_simulation()

            pnl_in = sum(trades_in)
            pnl_out = sum(trades_out)
            total_oos_pnl += pnl_out

            status = "PASSED ✅" if pnl_out > 0 else "FAILED ❌"
            if pnl_out > 0:
                passed_windows += 1

            print(f" Window {w+1}: IS PnL: ${pnl_in:,.2f} | OOS PnL: ${pnl_out:,.2f} -> {status}")

        print("-" * 60)
        print(f" Total Cumulative OOS PnL: ${total_oos_pnl:,.2f}")
        print(f" Robustness Score:         {passed_windows}/{windows-1} Windows Passed")
        print("=" * 60 + "\n")

if __name__ == "__main__":
    candles = DataLoader.load_ohlcv()
    bt = BacktestEngine(candle_data=candles)
    bt.run()

    trades_pnl = [pos.get('pnl', 0.0) for pos in bt.pm.closed_positions]
    InstitutionalValidator.monte_carlo_stress_test(trades_pnl)
    InstitutionalValidator.rolling_walk_forward_test(windows=4)
