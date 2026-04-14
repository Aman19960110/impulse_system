class Position:
    def __init__(self):
        self.active = False
        self.entry_price = None
        self.sl = None
        self.tp = None
        self.qty = None
        self.entry_date = None

class Strategy:

    def __init__(self):
        self.position = Position()

        # RSI trigger state
        self.rsi_trigger = False
        self.steps_since_trigger = 0
        self.max_wait = 5

        self.prev_row = None
        self.trades = []
        self.capital = 100000

    def run(self, row):

        # =========================
        # 1. Manage Existing Position
        # =========================
        if self.position.active:

            # Stop Loss
            if row['Close'] <= self.position.sl:
                exit_price = row['Close']
                pnl = (exit_price - self.position.entry_price) * self.position.qty
                self.capital += pnl

                self.trades.append({
                    'entry': self.position.entry_price,
                    'exit': exit_price,
                    'pnl': pnl,
                    'type': 'SL'
                })

                self.position = Position()
                print(f"SL hit at {exit_price}")

            # Take Profit
            elif row['High'] >= self.position.tp:
                exit_price = self.position.tp
                pnl = (exit_price - self.position.entry_price) * self.position.qty
                self.capital += pnl

                self.trades.append({
                    'entry': self.position.entry_price,
                    'exit': exit_price,
                    'pnl': pnl,
                    'type': 'TP'
                })

                self.position = Position()
                print(f"TP hit at {exit_price}")

        # =========================
        # 2. RSI Trigger Logic
        # =========================
        if not self.position.active:

            # Activate trigger
            if (row['weekly_trend'] != -1) and (row['rsi'] <= 20):
                self.rsi_trigger = True
                self.steps_since_trigger = 0
                print("RSI trigger activated")

            # Maintain trigger window
            if self.rsi_trigger:
                self.steps_since_trigger += 1

                if self.steps_since_trigger > self.max_wait:
                    self.rsi_trigger = False
                    print("RSI trigger expired")

        # =========================
        # 3. Entry Logic
        # =========================
        if (not self.position.active and 
            self.rsi_trigger and 
            self.prev_row is not None):

            if row['daily_trend'] != -1:

                # Breakout condition
                if row['Close'] > self.prev_row['High']:

                    entry_price = row['Close']
                    risk = entry_price - row['Low']

                    if risk <= 0:
                        return

                    sl = entry_price - risk
                    tp = entry_price + 3 * risk
                    qty = 1000 / risk

                    # Enter position
                    self.position.active = True
                    self.position.entry_price = entry_price
                    self.position.sl = sl
                    self.position.tp = tp
                    self.position.qty = qty
                    self.position.entry_date = row.name

                    self.rsi_trigger = False

                    print(f"BUY at {entry_price} | SL: {sl} | TP: {tp}")

        # =========================
        # 4. Update Previous Row
        # =========================
        self.prev_row = row