import uuid
import time
from logger import setup_logger

logger = setup_logger("ExecutionEngine")

class PaperExecutionEngine:
    def __init__(self):
        self.open_positions = []
        self.order_history = []
        self.processed_ids = set()

    def generate_order_id(self, symbol: str, action: str, price: float) -> str:
        """
        Idempotency ke liye unique Client Order ID generate karta hai.
        """
        raw_key = f"{symbol}_{action}_{price}_{int(time.time())}"
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, raw_key))

    def execute_order(self, trade_proposal: dict) -> dict:
        """
        Approved trade command ko paper trade position me convert karta hai.
        """
        if not trade_proposal.get("approved"):
            logger.warning("Execution Skipped: Proposal approved nahi hai.")
            return {"status": "REJECTED", "reason": trade_proposal.get("reason")}

        # Idempotency Check
        order_id = self.generate_order_id(
            trade_proposal["symbol"],
            trade_proposal["action"],
            trade_proposal["entry_price"]
        )

        if order_id in self.processed_ids:
            logger.error(f"Duplicate Order Blocked! ID: {order_id}")
            return {"status": "BLOCKED", "reason": "Duplicate Order Detected"}

        self.processed_ids.add(order_id)

        position = {
            "order_id": order_id,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "symbol": trade_proposal["symbol"],
            "action": trade_proposal["action"],
            "entry_price": trade_proposal["entry_price"],
            "lot_size": trade_proposal["lot_size"],
            "stop_loss": trade_proposal["stop_loss"],
            "take_profit": trade_proposal["take_profit"],
            "status": "OPEN"
        }

        self.open_positions.append(position)
        self.order_history.append(position)

        logger.info(f"PAPER ORDER EXECUTED! ID: {order_id[:8]}... | {position['action']} {position['lot_size']} {position['symbol']} @ ${position['entry_price']}")
        return {"status": "FILLED", "order_id": order_id, "position": position}

# Quick Test Code
if __name__ == "__main__":
    executor = PaperExecutionEngine()

    mock_proposal = {
        "approved": True,
        "action": "BUY",
        "symbol": "XAUUSD",
        "entry_price": 2692.0,
        "stop_loss": 2687.0,
        "take_profit": 2702.0,
        "lot_size": 0.2
    }

    result = executor.execute_order(mock_proposal)

    print("\n--- Paper Execution Result ---")
    print(f"Status: {result['status']}")
    print(f"Order ID: {result['order_id']}")
    print(f"Open Positions Count: {len(executor.open_positions)}")
