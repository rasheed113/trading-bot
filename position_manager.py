from logger import setup_logger
from performance_analytics import TradeLogger

logger = setup_logger("PositionManager")

class PositionManager:
    def __init__(self, break_even_trigger=None, trailing_step=None):
        self.open_positions = []
        self.closed_positions = []
        self.trade_counter = 0

    def add_position(self, trade_proposal: dict, candle: dict):
        self.trade_counter += 1
        atr = trade_proposal.get('atr', 2.50)
        action = trade_proposal.get('type') or trade_proposal.get('action')
        entry = trade_proposal['entry_price']

        # Phase 1: ATR Dynamic Risk Parameters
        sl_dist = 1.5 * atr
        tp_dist = 3.0 * atr

        if action == 'BUY':
            sl = round(entry - sl_dist, 2)
            tp = round(entry + tp_dist, 2)
        else:
            sl = round(entry + sl_dist, 2)
            tp = round(entry - tp_dist, 2)

        pos = {
            'trade_id': self.trade_counter,
            'entry_time': candle.get('time', 'N/A'),
            'type': action,
            'entry_price': entry,
            'stop_loss': sl,
            'take_profit': tp,
            'atr': atr,
            'rsi': trade_proposal.get('rsi', 0.0),
            'ema20': trade_proposal.get('ema20', 0.0),
            'ema50': trade_proposal.get('ema50', 0.0),
            'ema200': trade_proposal.get('ema200', 0.0),
            'adx': trade_proposal.get('adx', 0.0),
            'session': trade_proposal.get('session', 'N/A'),
            'lot_size': trade_proposal.get('lot_size', 0.1),
            'break_even': False,
            'be_trigger_dist': 1.5 * atr,
            'trailing_dist': 1.0 * atr,  # Distance from peak/trough for trailing SL
            'highest_price': candle['high'],
            'lowest_price': candle['low']
        }
        self.open_positions.append(pos)
        logger.info(f"Position #{pos['trade_id']} Tracked: {pos['type']} @ ${pos['entry_price']} | SL: ${pos['stop_loss']} | TP: ${pos['take_profit']} | ATR: {atr}")

    def update_positions(self, candle: dict) -> float:
        high = candle['high']
        low = candle['low']
        time_str = candle.get('time', 'N/A')

        total_realized_pnl = 0.0
        remaining_positions = []

        for pos in self.open_positions:
            p_type = pos['type']
            entry = pos['entry_price']
            tp = pos['take_profit']
            lot = pos['lot_size']
            atr = pos['atr']

            closed = False
            pnl = 0.0
            exit_reason = ""
            exit_price = 0.0

            if p_type == 'BUY':
                pos['highest_price'] = max(pos['highest_price'], high)
                
                # 1. Break-Even Activation
                if not pos['break_even'] and (high - entry) >= pos['be_trigger_dist']:
                    pos['stop_loss'] = entry + 0.10
                    pos['break_even'] = True
                    logger.info(f"🛡️ BREAK-EVEN ACTIVATED | BUY #{pos['trade_id']} SL moved to ${pos['stop_loss']}")

                # 2. Dynamic Trailing Stop (Maintains 1.0 * ATR distance behind highest price)
                elif pos['break_even']:
                    new_sl = round(pos['highest_price'] - pos['trailing_dist'], 2)
                    if new_sl > pos['stop_loss']:
                        pos['stop_loss'] = new_sl
                        logger.info(f"📈 TRAILING STOP UPDATED | BUY #{pos['trade_id']} SL raised to ${pos['stop_loss']}")

                # 3. Take Profit
                if high >= tp:
                    exit_price = tp
                    pnl = round((tp - entry) * lot * 100.0, 2)
                    exit_reason = "TAKE_PROFIT"
                    closed = True
                # 4. Stop Loss / Trailing / Break-Even
                elif low <= pos['stop_loss']:
                    exit_price = pos['stop_loss']
                    pnl = round((exit_price - entry) * lot * 100.0, 2)
                    exit_reason = "TRAILING_STOP" if pos['break_even'] and exit_price > entry else ("BREAK_EVEN" if pos['break_even'] else "STOP_LOSS")
                    closed = True

            elif p_type == 'SELL':
                pos['lowest_price'] = min(pos['lowest_price'], low)

                # 1. Break-Even Activation
                if not pos['break_even'] and (entry - low) >= pos['be_trigger_dist']:
                    pos['stop_loss'] = entry - 0.10
                    pos['break_even'] = True
                    logger.info(f"🛡️ BREAK-EVEN ACTIVATED | SELL #{pos['trade_id']} SL moved to ${pos['stop_loss']}")

                # 2. Dynamic Trailing Stop (Maintains 1.0 * ATR distance above lowest price)
                elif pos['break_even']:
                    new_sl = round(pos['lowest_price'] + pos['trailing_dist'], 2)
                    if new_sl < pos['stop_loss']:
                        pos['stop_loss'] = new_sl
                        logger.info(f"📉 TRAILING STOP UPDATED | SELL #{pos['trade_id']} SL lowered to ${pos['stop_loss']}")

                # 3. Take Profit
                if low <= tp:
                    exit_price = tp
                    pnl = round((entry - tp) * lot * 100.0, 2)
                    exit_reason = "TAKE_PROFIT"
                    closed = True
                # 4. Stop Loss / Trailing / Break-Even
                elif high >= pos['stop_loss']:
                    exit_price = pos['stop_loss']
                    pnl = round((entry - exit_price) * lot * 100.0, 2)
                    exit_reason = "TRAILING_STOP" if pos['break_even'] and exit_price < entry else ("BREAK_EVEN" if pos['break_even'] else "STOP_LOSS")
                    closed = True

            if closed:
                total_realized_pnl += pnl
                pos['pnl'] = pnl
                pos['exit_time'] = time_str
                pos['exit_price'] = exit_price
                pos['exit_reason'] = exit_reason
                
                self.closed_positions.append(pos)
                
                TradeLogger.log_trade({
                    "trade_id": pos['trade_id'],
                    "entry_time": pos['entry_time'],
                    "exit_time": pos['exit_time'],
                    "action": pos['type'],
                    "entry_price": pos['entry_price'],
                    "exit_price": pos['exit_price'],
                    "pnl": pos['pnl'],
                    "exit_reason": pos['exit_reason'],
                    "atr": pos['atr'],
                    "rsi": pos['rsi'],
                    "ema20": pos['ema20'],
                    "ema50": pos['ema50'],
                    "ema200": pos['ema200'],
                    "adx": pos['adx'],
                    "session": pos['session']
                })
            else:
                remaining_positions.append(pos)

        self.open_positions = remaining_positions
        return total_realized_pnl
