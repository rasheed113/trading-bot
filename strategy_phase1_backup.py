from filters import QuantitativeIndicators

class StrategyEngine:
    def __init__(self, rsi_period=14, overbought=68, oversold=32, cooldown_bars=1, use_phase2_filters=False):
        self.rsi_period = rsi_period
        self.overbought = overbought
        self.oversold = oversold
        self.cooldown_bars = cooldown_bars
        self.use_phase2_filters = use_phase2_filters
        self.last_trade_bar = -999

    def analyze(self, candles: list, current_bar_idx: int = 0) -> dict:
        if len(candles) < 200:
            return {'action': 'HOLD', 'price': candles[-1]['close']}

        current_price = candles[-1]['close']
        rsi = QuantitativeIndicators.calculate_wilder_rsi(candles, self.rsi_period)
        atr = QuantitativeIndicators.calculate_atr(candles, 14)
        ema20 = QuantitativeIndicators.calculate_ema(candles, 20)
        ema50 = QuantitativeIndicators.calculate_ema(candles, 50)
        ema200 = QuantitativeIndicators.calculate_ema(candles, 200)
        adx = QuantitativeIndicators.calculate_adx(candles, 14)

        signal_meta = {
            'price': current_price,
            'rsi': rsi,
            'atr': atr,
            'ema20': ema20,
            'ema50': ema50,
            'ema200': ema200,
            'adx': adx,
            'session': "24/7"
        }

        if (current_bar_idx - self.last_trade_bar) < self.cooldown_bars:
            return {'action': 'HOLD', **signal_meta}

        # PHASE 1 ISOLATED BASELINE (Pure Oversold/Overbought Trigger)
        if not self.use_phase2_filters:
            if rsi < self.oversold:
                self.last_trade_bar = current_bar_idx
                return {'action': 'BUY', **signal_meta}
            elif rsi > self.overbought:
                self.last_trade_bar = current_bar_idx
                return {'action': 'SELL', **signal_meta}

        # PHASE 2 FILTERED ENGINE (Kept ready for Phase 2)
        else:
            if current_price > ema200 and ema20 > ema50 and rsi < self.oversold:
                self.last_trade_bar = current_bar_idx
                return {'action': 'BUY', **signal_meta}
            elif current_price < ema200 and ema20 < ema50 and rsi > self.overbought:
                self.last_trade_bar = current_bar_idx
                return {'action': 'SELL', **signal_meta}

        return {'action': 'HOLD', **signal_meta}
