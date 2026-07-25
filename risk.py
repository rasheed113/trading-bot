class RiskEngine:
    def __init__(self, max_daily_loss_pct=2.0, max_trade_risk_pct=1.0):
        self.max_daily_loss_pct = max_daily_loss_pct
        self.max_trade_risk_pct = max_trade_risk_pct

    def evaluate_trade(
        self,
        signal: dict,
        account_balance: float,
        current_daily_loss_pct: float,
        open_trades_count: int
    ):

        if current_daily_loss_pct >= self.max_daily_loss_pct:
            return {
                "approved": False,
                "reason": "Daily loss limit reached"
            }

        if open_trades_count >= 1:
            return {
                "approved": False,
                "reason": "Position already open"
            }

        entry = signal["price"]
        atr = signal.get("atr", 2.0)

        sl_distance = max(4.0, atr * 1.5)
        tp_distance = sl_distance * 2.2

        risk_amount = account_balance * (
            self.max_trade_risk_pct / 100
        )

        lot_size = max(
            0.10,
            round(risk_amount / (sl_distance * 100), 2)
        )

        if signal["action"] == "BUY":
            sl = round(entry - sl_distance, 2)
            tp = round(entry + tp_distance, 2)
        else:
            sl = round(entry + sl_distance, 2)
            tp = round(entry - tp_distance, 2)

        return {
            "approved": True,
            "action": signal["action"],
            "symbol": "XAUUSD",
            "entry_price": entry,
            "stop_loss": sl,
            "take_profit": tp,
            "lot_size": lot_size,
            "atr": atr,
            "adx": signal.get("adx"),
            "rsi": signal.get("rsi"),
            "ema20": signal.get("ema20"),
            "ema50": signal.get("ema50"),
            "ema200": signal.get("ema200"),
            "session": signal.get("session"),
        }
