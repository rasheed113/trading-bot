from logger import setup_logger

logger = setup_logger("QuantitativeIndicators")

class InstitutionalFilter:
    """Placeholder wrapper for session & institutional volatility checks."""
    @staticmethod
    def is_session_active(time_str: str, allowed_sessions: list = None) -> bool:
        return True

class QuantitativeIndicators:
    @staticmethod
    def calculate_atr(candles: list, period: int = 14) -> float:
        if len(candles) < period + 1:
            return 2.50

        tr_list = []
        for i in range(1, len(candles)):
            h = candles[i]['high']
            l = candles[i]['low']
            cp = candles[i-1]['close']
            tr = max(h - l, abs(h - cp), abs(l - cp))
            tr_list.append(tr)

        if not tr_list:
            return 2.50

        atr = sum(tr_list[:period]) / period
        for i in range(period, len(tr_list)):
            atr = ((atr * (period - 1)) + tr_list[i]) / period
        return round(atr, 2)

    @staticmethod
    def calculate_wilder_rsi(candles: list, period: int = 14) -> float:
        if len(candles) < period + 1:
            return 50.0

        closes = [c['close'] for c in candles]
        gains, losses = [], []

        for i in range(1, len(closes)):
            change = closes[i] - closes[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0.0)
            else:
                gains.append(0.0)
                losses.append(abs(change))

        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period

        for i in range(period, len(gains)):
            avg_gain = ((avg_gain * (period - 1)) + gains[i]) / period
            avg_loss = ((avg_loss * (period - 1)) + losses[i]) / period

        if avg_loss == 0:
            return 100.0

        rs = avg_gain / avg_loss
        return round(100.0 - (100.0 / (1.0 + rs)), 2)

    @staticmethod
    def calculate_ema(candles: list, period: int) -> float:
        if len(candles) < period:
            return candles[-1]['close'] if candles else 0.0

        closes = [c['close'] for c in candles]
        multiplier = 2 / (period + 1)
        ema = sum(closes[:period]) / period

        for price in closes[period:]:
            ema = (price - ema) * multiplier + ema

        return round(ema, 2)

    @staticmethod
    def calculate_adx(candles: list, period: int = 14) -> float:
        if len(candles) < (period * 2) + 1:
            return 20.0

        plus_dm, minus_dm, tr_list = [], [], []
        for i in range(1, len(candles)):
            h_diff = candles[i]['high'] - candles[i-1]['high']
            l_diff = candles[i-1]['low'] - candles[i]['low']

            p_dm = h_diff if (h_diff > l_diff and h_diff > 0) else 0.0
            m_dm = l_diff if (l_diff > h_diff and l_diff > 0) else 0.0

            tr = max(
                candles[i]['high'] - candles[i]['low'],
                abs(candles[i]['high'] - candles[i-1]['close']),
                abs(candles[i]['low'] - candles[i-1]['close'])
            )

            plus_dm.append(p_dm)
            minus_dm.append(m_dm)
            tr_list.append(tr)

        tr_smooth = sum(tr_list[:period])
        p_dm_smooth = sum(plus_dm[:period])
        m_dm_smooth = sum(minus_dm[:period])

        dx_list = []
        for i in range(period, len(tr_list)):
            tr_smooth = tr_smooth - (tr_smooth / period) + tr_list[i]
            p_dm_smooth = p_dm_smooth - (p_dm_smooth / period) + plus_dm[i]
            m_dm_smooth = m_dm_smooth - (m_dm_smooth / period) + minus_dm[i]

            p_di = (p_dm_smooth / tr_smooth * 100) if tr_smooth > 0 else 0
            m_di = (m_dm_smooth / tr_smooth * 100) if tr_smooth > 0 else 0

            di_sum = p_di + m_di
            dx = (abs(p_di - m_di) / di_sum * 100) if di_sum > 0 else 0
            dx_list.append(dx)

        if not dx_list:
            return 20.0

        adx = sum(dx_list[:period]) / period
        for i in range(period, len(dx_list)):
            adx = ((adx * (period - 1)) + dx_list[i]) / period

        return round(adx, 2)
