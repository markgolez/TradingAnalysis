import pandas as pd
import numpy as np
from scipy.stats import linregress
import cbot as cb
import random


def compute_trend(prices):
    if len(prices) < 2:  # Need at least two points
        return np.nan
    x = np.arange(len(prices))  # Time indices
    slope, _, _, _, _ = linregress(x, prices)  # Linear regression
    return 'Uptrend' if slope > 0 else 'Downtrend'


trades = []

amount_trade = 5000
bid = ''
portfolio = {'Capital': 100000, "No of Trades": 0,
             "Unrealized P/L": 0, "P/L": 0, 'Equity': 0}
portfolio['Equity'] = portfolio['Capital']+portfolio['Unrealized P/L']


def process_trade(trade, data):

    if trade['Bid'] == 'Buy':
        new_trx = {
            'ID': id,
            'Bid': trade['Bid'],
            'Ticker': trade['Ticker'],
            'Open Date': data['Date'][0],
            'Amount': trade['Amount'],
            'Price': data['Price'][0],
            'Qty': trade['Amount']/data['Price'][0]
        }

    elif trade['Bid'] == 'Sell':
        new_trx = {
            'ID': trade['ID'],
            'Bid': trade['Bid'],
            'Ticker': trade['Ticker'],
            'Close Date': data['Date'][0],
            'Amount': trade['Qty']*data['Price'][0],
            'Price': data['Price'][0],
            'Qty': trade['Qty']
        }
    print(new_trx)

    return new_trx


def fill_order(order, data):
    new_trx = []
    if order['Bid'] == "Buy":
        open_trade = {
            'Bid': order['Bid'],
            'Ticker': order['Ticker'],
            'Amount': order['Amount'],
        }
        trade = process_trade(open_trade, data)
        trades.append(trade)
        new_trx.append(trade)
        update_portfolio(trade, data)

    elif order['Bid'] == "Sell":
        open_trades = [d for d in trades if d.get("Bid") == "Buy"]
        if not open_trades:
            return new_trx
        elif open_trades:
            for each_open_trade in open_trades:
                close_trade = {
                    'ID': each_open_trade['ID'],
                    'Bid': 'Sell',
                    'Ticker': each_open_trade['Ticker'],
                    'Qty': each_open_trade['Qty']
                }

                trade = process_trade(close_trade)
                trades.append(trade)
                new_trx.append(trade)
                update_portfolio(trade, data)

    # print(new_trx)

    return new_trx


def update_portfolio(trade, data):
    if trade['Bid'] == 'Buy':
        portfolio['Equity'] -= trade['Amount']
        portfolio['No of Trades'] += 1
        portfolio['Equity'] += data['Price']*trade['Qty']

    elif trade['Bid'] == 'Sell':
        portfolio['Equity'] += trade['Amount']
        portfolio['No of Trades'] += 1
        portfolio['Equity'] -= data['Price']*trade['Qty']

    print(portfolio)

    return trade


def trade_bot():
    ticker = 'BTC'
    path = 'excel/crypto_prices/'+ticker+'.xlsx'
    df = pd.read_excel(path, sheet_name=ticker)

    # print(df)
    id_number = 0
    for i in range(201, 1000):
        order = {'Ticker': ticker, 'Amount': amount_trade, 'Bid': ''}
        test_data = pd.DataFrame(df.iloc[-i:])
        test_data = cb.main(test_data)

        # print(test_data)
        if test_data['Bid1'][1] == "Buy" and test_data["MACD_Bid"][1] == "Buy":
            order['Bid'] = "Buy"
        elif test_data['Bid1'][1] == "Sell" and test_data["MACD_Bid"][1] == "Sell":
            order['Bid'] = "Sell"
        else:
            order['Bid'] = 'Neutral'

        print(order)
        if order['Bid'] == 'Neutral':
            pass
        elif order['Bid'] == "Buy" or order['Bid'] == "Sell":
            id_number += 1
            order['ID'] = id_number
            print("New Trax Here")
            order = fill_order(order, test_data)
            print(order)


trade_bot()
