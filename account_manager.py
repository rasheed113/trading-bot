from logger import setup_logger

logger = setup_logger("AccountManager")

class AccountManager:
    def __init__(self, initial_balance=10000.0, leverage=100):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.equity = initial_balance
        self.used_margin = 0.0
        self.free_margin = initial_balance
        self.leverage = leverage
        self.realized_pnl = 0.0
        self.floating_pnl = 0.0

    def update_account(self, open_positions: list, current_price: float):
        """
        Floating PnL, Equity, aur Margin real-time calculate karta hai.
        """
        self.floating_pnl = sum(pos.get('floating_pnl', 0.0) for pos in open_positions)
        self.equity = self.balance + self.floating_pnl

        # Calculate Margin for open Gold positions
        # Standard Contract Size = 100 oz Gold
        total_lots = sum(pos.get('lot_size', 0.0) for pos in open_positions)
        self.used_margin = (total_lots * 100 * current_price) / self.leverage if self.leverage > 0 else 0.0
        self.free_margin = self.equity - self.used_margin

    def apply_realized_pnl(self, pnl_amount: float):
        """Trade close hone par Balance aur Realized PnL update karta hai."""
        self.balance += pnl_amount
        self.realized_pnl += pnl_amount
        self.equity = self.balance + self.floating_pnl
        logger.info(f"Account Balance Updated: ${self.balance:,.2f} | PnL: ${pnl_amount:,.2f}")

    def get_summary() -> dict:
        return {
            "balance": round(self.balance, 2),
            "equity": round(self.equity, 2),
            "used_margin": round(self.used_margin, 2),
            "free_margin": round(self.free_margin, 2),
            "realized_pnl": round(self.realized_pnl, 2),
            "floating_pnl": round(self.floating_pnl, 2)
        }

if __name__ == "__main__":
    acc = AccountManager(initial_balance=10000.0)
    acc.apply_realized_pnl(200.0)
    print("Account Summary Test:", acc.balance)
