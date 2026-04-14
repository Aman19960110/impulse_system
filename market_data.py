import yfinance as yf
import pandas_ta as ta
import numpy as np


def get_data(ticker,start='2016-01-01',end='2026-04-14',base_data_interval='1d',resample_interval='W-MON'):
    #get data from yf finance
    data = yf.download(ticker,start=start,end=end,interval=base_data_interval,auto_adjust=False,multi_level_index=False)

    #resample it to weekly
    resampled_df = data.resample(resample_interval,label='left',closed='left').agg({
    'Open': 'first',
    'High': 'max',
    'Low': 'min',
    'Close': 'last',
    'Volume': 'sum'
    })

    #ADDING INDICATORS
    resampled_df['26_ema'] = ta.ema(resampled_df['Close'],length=26)
    resampled_df['13_ema'] = ta.ema(resampled_df['Close'],length=13)
    resampled_df['macd_hist'] = ta.macd(resampled_df['Close'],fast=12,slow=26,signal=9)['MACDh_12_26_9']

    #ADDING WEEKLY TREADN INDICATOR
    resampled_df['26_ema_slope_weekly'] = np.where(
        resampled_df['26_ema'] > resampled_df['26_ema'].shift(1),1,-1
    )
    resampled_df['macd_hist_slop_weekly'] = np.where(
        resampled_df['macd_hist']>resampled_df['macd_hist'].shift(1),1,-1
    )
    resampled_df['weekly_trend'] = np.where(
        (resampled_df['26_ema_slope_weekly'] == 1)&(resampled_df['macd_hist_slop_weekly']==1),
        1,
        np.where(
            (resampled_df['26_ema_slope_weekly'] == -1)&(resampled_df['macd_hist_slop_weekly']== -1),
        -1,
        0        
        )
    )
    
    resampled_df[['26_ema_slope_weekly', 'macd_hist_slop_weekly', 'weekly_trend']] = resampled_df[['26_ema_slope_weekly', 'macd_hist_slop_weekly', 'weekly_trend']].shift(1)

    #adding indicator on daily
    data['26_ema'] = ta.ema(data['Close'],length=26)
    data['13_ema'] = ta.ema(data['Close'],length=13)
    data['macd_hist'] = ta.macd(data['Close'],fast=12,slow=26,signal=9)['MACDh_12_26_9']

    #ADDING WEEKLY TREADN INDICATOR
    data['26_ema_slope_daily'] = np.where(
        data['26_ema'] > data['26_ema'].shift(1),1,-1
    )
    data['macd_hist_slop_daily'] = np.where(
        data['macd_hist'] > data['macd_hist'].shift(1),1,-1
    )
    data['daily_trend'] = np.where(
        (data['26_ema_slope_daily'] == 1)&(data['macd_hist_slop_daily']==1),
        1,
        np.where(
            (data['26_ema_slope_daily'] == -1)&(data['macd_hist_slop_daily']== -1),
        -1,
        0        
        )
    )
    data['rsi'] = ta.rsi(data['Close'],length=2)

    data[['26_ema_slope_weekly', 'macd_hist_slop_weekly', 'weekly_trend']] = resampled_df[['26_ema_slope_weekly', 'macd_hist_slop_weekly', 'weekly_trend']].reindex(data.index,method='ffill')
    data = data.dropna()
    return data,resampled_df