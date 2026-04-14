class Position:
    def __init__(self):
        self.active = False
        self.entry_price = None
        self.sl = None
        self.tp = None
        self.qty = None
        self.entry_date = None
        self.entry_weekly_trend = None
        self.entry_daily_trend = None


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

        current_date = row.name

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
                    'entry_price': self.position.entry_price,
                    'exit_price': exit_price,
                    'entry_date': self.position.entry_date,
                    'exit_date': current_date,
                    'pnl': pnl,
                    'type': 'SL',
                    'weekly_trend': self.position.entry_weekly_trend,
                    'daily_trend': self.position.entry_daily_trend
                })

                print(f"[EXIT - SL] Date: {current_date} | Entry: {self.position.entry_price} | Exit: {exit_price} | PnL: {pnl:.2f} | Capital: {self.capital:.2f}")

                self.position = Position()

            # Take Profit
            elif row['High'] >= self.position.tp:
                exit_price = self.position.tp
                pnl = (exit_price - self.position.entry_price) * self.position.qty
                self.capital += pnl

                self.trades.append({
                    'entry_price': self.position.entry_price,
                    'exit_price': exit_price,
                    'entry_date': self.position.entry_date,
                    'exit_date': current_date,
                    'pnl': pnl,
                    'type': 'TP',
                    'weekly_trend': self.position.entry_weekly_trend,
                    'daily_trend': self.position.entry_daily_trend
                })

                print(f"[EXIT - TP] Date: {current_date} | Entry: {self.position.entry_price} | Exit: {exit_price} | PnL: {pnl:.2f} | Capital: {self.capital:.2f}")

                self.position = Position()

        # =========================
        # 2. RSI Trigger Logic
        # =========================
        if not self.position.active:

            # Activate trigger
            if (row['weekly_trend'] != -1) and (row['rsi'] <= 20):
                self.rsi_trigger = True
                self.steps_since_trigger = 0
                print(f"[TRIGGER ON] Date: {current_date} | RSI: {row['rsi']}")

            # Maintain trigger window
            if self.rsi_trigger:
                self.steps_since_trigger += 1

                if self.steps_since_trigger > self.max_wait:
                    self.rsi_trigger = False
                    print(f"[TRIGGER OFF] Date: {current_date} | Expired")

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
                    risk = entry_price - self.prev_row['Low']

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
                    self.position.entry_date = current_date
                    self.position.entry_weekly_trend = row['weekly_trend']
                    self.position.entry_daily_trend = row['daily_trend']

                    self.rsi_trigger = False

                    print(
                        f"[ENTRY] Date: {current_date} | Price: {entry_price} | "
                        f"SL: {sl} | TP: {tp} | Qty: {qty:.2f} | "
                        f"WTrend: {row['weekly_trend']} | DTrend: {row['daily_trend']}"
                    )

        # =========================
        # 4. Update Previous Row
        # =========================
        self.prev_row = row