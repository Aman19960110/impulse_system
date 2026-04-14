from market_data import get_data
from strategy import Strategy

data,_ = get_data('mcx.ns')
strategy = Strategy()
for i,row in data.iterrows():
    strategy.run(row)
  
