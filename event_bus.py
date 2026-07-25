from enum import Enum, auto
from typing import Callable, Dict, List, Any
from logger import setup_logger

logger = setup_logger("EventBus")

class EventType(Enum):
    MARKET_DATA_RECEIVED = auto()
    INDICATORS_CALCULATED = auto()
    SIGNAL_GENERATED = auto()
    RISK_APPROVED = auto()
    ORDER_SUBMITTED = auto()
    ORDER_FILLED = auto()

class EventBus:
    def __init__(self):
        self._subscribers: Dict[EventType, List[Callable[[Any], None]]] = {}

    def subscribe(self, event_type: EventType, handler: Callable[[Any], None]):
        """Kisi event type ke sath listener function connect karta hai."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        logger.info(f"Subscribed: {handler.__name__} -> {event_type.name}")

    def publish(self, event_type: EventType, payload: Any):
        """Event broadcast karta hai taake saare listeners ko notification mil sake."""
        if event_type in self._subscribers:
            for handler in self._subscribers[event_type]:
                try:
                    handler(payload)
                except Exception as e:
                    logger.error(f"Error in listener {handler.__name__} on {event_type.name}: {e}")

# Quick Test Code
if __name__ == "__main__":
    bus = EventBus()

    # Ek simple handler test function
    def on_market_data(data):
        print(f"--> Received Market Data: {data}")

    # Event Subscribe
    bus.subscribe(EventType.MARKET_DATA_RECEIVED, on_market_data)

    # Event Publish Test
    bus.publish(EventType.MARKET_DATA_RECEIVED, {"symbol": "XAUUSD", "price": 2750.50})
