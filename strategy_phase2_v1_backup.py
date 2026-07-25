from filters import QuantitativeIndicators
from indicators import TechnicalIndicators


class StrategyEngine:
    def __init__(
        self,
        rsi_period=14,
        overbought=68,
        oversold=32,
        cooldown_bars=3,
        use_phase2_filters=True
    ):
        self.rsi_period = rsi_period
        self.overbought = overbought
        self.oversold = oversold
        self.cooldown_bars = cooldown_bars
        self.use_phase2_filters = use_phase2_filters
        self.last_trade_bar = -999


    def analyze(self, candles: list, current_bar_idx: int = 0) -> dict:

        if len(candles) < 200:
            return {
                'action': 'HOLD',
                'price': candles[-1]['close'],
                'reason': 'Not enough data'
            }


        current_price = candles[-1]['close']

        rsi = QuantitativeIndicators.calculate_wilder_rsi(
            candles, self.rsi_period
        )

        atr = QuantitativeIndicators.calculate_atr(
            candles, 14
        )

        ema20 = QuantitativeIndicators.calculate_ema(
            candles, 20
        )

        ema50 = QuantitativeIndicators.calculate_ema(
            candles, 50
        )

        ema200 = QuantitativeIndicators.calculate_ema(
            candles, 200
        )

        adx = QuantitativeIndicators.calculate_adx(
            candles, 14
        )


        closes = [c['close'] for c in candles]

        bb = TechnicalIndicators.calculate_bollinger_bands(
            closes
        )


        signal_meta = {
            'price': current_price,
            'rsi': rsi,
            'atr': atr,
            'ema20': ema20,
            'ema50': ema50,
            'ema200': ema200,
            'adx': adx,
            'bb_upper': bb['upper'],
            'bb_lower': bb['lower'],
            'session': '24/7'
        }


        if (current_bar_idx - self.last_trade_bar) < self.cooldown_bars:
            return {
                'action': 'HOLD',
                **signal_meta,
                'reason': 'Cooldown active'
            }



        # ==========================
        # PHASE 2 FILTER ENGINE
        # ==========================

        if self.use_phase2_filters:


            # BUY CONDITIONS
            if (
                current_price > ema200
                and ema20 > ema50
                and rsi < self.oversold
                and adx > 25
                and current_price <= bb['lower']
            ):
                self.last_trade_bar = current_bar_idx

                return {
                    'action': 'BUY',
                    **signal_meta,
                    'reason': 'Trend + RSI + ADX + BB confirmed'
                }



            # SELL CONDITIONS
            elif (
                current_price < ema200
                and ema20 < ema50
                and rsi > self.overbought
                and adx > 25
                and current_price >= bb['upper']
            ):
                self.last_trade_bar = current_bar_idx

                return {
                    'action': 'SELL',
                    **signal_meta,
                    'reason': 'Trend + RSI + ADX + BB confirmed'
                }



        return {
            'action': 'HOLD',
            **signal_meta,
            'reason': 'No valid setup'
        }
