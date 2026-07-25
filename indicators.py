import math
from logger import setup_logger

logger = setup_logger("Indicators")

class TechnicalIndicators:
    @staticmethod
    def calculate_rsi(prices: list, period: int = 14) -> float:
        """
        Pure Python se RSI calculate karta hai.
        prices: Recent close prices ki list (min length: period + 1)
        """
        if len(prices) < period + 1:
            return 50.0  # Neutral value if data is insufficient

        gains = []
        losses = []

        for i in range(1, len(prices)):
            change = prices[i] - prices[i - 1]
            if change > 0:
                gains.append(change)
                losses.append(0.0)
            else:
                gains.append(0.0)
                losses.append(abs(change))

        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period

        if avg_loss == 0:
            return 100.0  # Maximum RSI

        rs = avg_gain / avg_loss
        rsi = 100.0 - (100.0 / (1.0 + rs))
        return round(rsi, 2)

    @staticmethod
    def calculate_bollinger_bands(prices: list, period: int = 20, std_dev_mult: float = 2.0) -> dict:
        """
        Pure Python se Bollinger Bands calculate karta hai.
        """
        if len(prices) < period:
            last_price = prices[-1] if prices else 0.0
            return {"upper": last_price, "middle": last_price, "lower": last_price}

        recent_prices = prices[-period:]
        sma = sum(recent_prices) / period

        # Calculate Standard Deviation
        variance = sum((x - sma) ** 2 for x in recent_prices) / period
        std_dev = math.sqrt(variance)

        upper_band = sma + (std_dev * std_dev_mult)
        lower_band = sma - (std_dev * std_dev_mult)

        return {
            "upper": round(upper_band, 2),
            "middle": round(sma, 2),
            "lower": round(lower_band, 2)
        }

# Quick Test Code
if __name__ == "__main__":
    # Test Data: Fake Gold Prices
    test_prices = [
        2700, 2702, 2701, 2705, 2708, 2704, 2703, 2707, 2710, 2712,
        2709, 2715, 2718, 2714, 2711, 2708, 2705, 2702, 2698, 2695, 2692
    ]

    rsi_val = TechnicalIndicators.calculate_rsi(test_prices, period=14)
    bb_vals = TechnicalIndicators.calculate_bollinger_bands(test_prices, period=20)

    logger.info("Pure Python Indicators Math Test Complete!")
    print(f"Latest Price: ${test_prices[-1]}")
    print(f"RSI (14): {rsi_val}")
    print(f"BB Upper: ${bb_vals['upper']} | BB Middle: ${bb_vals['middle']} | BB Lower: ${bb_vals['lower']}")
