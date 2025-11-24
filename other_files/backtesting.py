from numba import cuda
from time import sleep
import datetime
import pandas as pd
from pandas import ExcelWriter
import numpy as np
from forex_python.bitcoin import BtcConverter
import xlrd
import threading
import predict
import currency_index as ci
import analysis as an
import aisklearn as sk
import cbot as cb
import rsi
import strategies
import os
from forex_python.converter import get_rate, CurrencyRates
import cryptocompare
import forexPairs as fp
import asyncio 


# import libraries
import MetaTrader5 as mt5
from datetime import datetime, timedelta


mt5.initialize()


async def getPrice(ticker):
 

    # request ohlc data a save them in a pandas DataFrame
    bars = mt5.copy_rates_range(ticker, TIMEFRAME, start_dt, end_dt)
    df = pd.DataFrame(bars)[['time','close']]
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.rename(columns = {'time':'Date', 'close':'Price'}, inplace = True) 
    df['Date'] = df['Date'].values[::-1]
    
    
    return df



async def getHistorical():
    tasks = []
    dfs= {}
    i = 0
    for pair in pairs:
        print(pair)
        try:
            dfs[pair] = await getPrice(pair)
            print(i)
            i = i + 1
        except:
            sleep(5)
            success = True 

    return dfs


def path_ticker_setup(market, today):
    
    # today = datetime.datetime.now().date()
    path = 'backtesting/rsi/'+str(today)
    compiled = 'compiled/'

    try:
        # Create target Directory
        os.mkdir(path)
        #print("Directory " , path ,  " Created ") 
    except FileExistsError:
        pass
        #print("Directory " , path ,  " already exists")

    try:
        # Create target Directory
        # os.mkdir(path+'/intraday')
        os.mkdir(path+'/crypto')
        os.mkdir(path+'/forex')
        
        
        #print("Directory " , path ,  " Created ") 
    except FileExistsError:
        pass
        #print("Directory " , path ,  " already exists")

    if market == 'crypto':
        # ticker = os.listdir('excel/crypto_prices/')
        # ticker = [x.split('.') for x in ticker]
        # tickers = [x[0] for x in ticker]
        # print(tickers)
        # indicator_path= 'excel/crypto_indicators/'
        # rsiPath = path + '/crypto/' 
        pass
    elif market == 'forex':
        indicator_path= 'backtesting/forex_indicators/'
        rsiPath = path + '/forex/' 
        

    return (indicator_path, rsiPath)






def getPriceOf(pair, date):
    # price = 
    return price


def calculateLot():
    lot = ''



    return lot


def calculateBidAmount():
    bidAmount = ''


    return bidAmount

# @cuda.jit
def openTrade(bids, startDate, newdfs):
    '''bids = {'Buy': buy, 'Sell': sell,'strongBuy': strong_buy, 'strongSell': strong_sell}'''
    print('Creating a trade')
    for bid, pairs in bids.items():
        
        for pair in pairs:
            # print(pair)
            # print(startDate)
            globals()["tradeId"] += 1
            lot = calculateLot()
            bidAmount = calculateBidAmount()
            price = newdfs[pair].iloc[0]["Price"]

            trade = {'Pair':pair, 'Open Date':startDate, 'Open Price': price,
                'Lot':lot,'Bid':bid, 'Closing Price': '', 'Closing Date':'', 
                'Bid Amount':bidAmount, 'Profit and Loss':0}
            openTrades[tradeId]= trade
            print(tradeId, bid, pair, 'at', price)
    
    return

# @cuda.jit

def takeProfitStopLossRule(price, open_trades_according_to_pair):
    
    for tradeId, values in open_trades_according_to_pair.items():
        if 'JPY' in values['Pair']:
            pips = int((price - values['Open Price'])*100)
            decimal = 0.01
        else:
            pips = int((price - values['Open Price'])*10000)
            decimal = 0.0001
        values['Profit and Loss'] = pips*((decimal/values['Open Price'])*100000)
        
        # Take Profit
        if pips > 20 and  (values['Bid'] == 'Buy' or values['Bid'] == 'strongBuy'):
            closedTrade = openTrades.pop(tradeId)
            closedTrades[tradeId] = closedTrade
            winningTrades.append(tradeId)
            globals()["profit"] = globals()['profit'] + values['Profit and Loss']
        elif pips < -20 and  (values['Bid'] == 'Sell' or values['Bid'] == 'strongSell'):
            closedTrade = openTrades.pop(tradeId)
            closedTrades[tradeId] = closedTrade
            winningTrades.append(tradeId)
            globals()["profit"] = globals()['profit'] - values['Profit and Loss']
        # Stop Loss
        if pips < -10 and  (values['Bid'] == 'Buy' or values['Bid'] == 'strongBuy'):
            closedTrade = openTrades.pop(tradeId)
            closedTrades[tradeId] = closedTrade
            losingTrades.append(tradeId)
            globals()["profit"] = globals()['profit'] + values['Profit and Loss']
        elif pips > 10 and  (values['Bid'] == 'Sell' or values['Bid'] == 'strongSell'):
            closedTrade = openTrades.pop(tradeId)
            closedTrades[tradeId] = closedTrade
            losingTrades.append(tradeId)
            globals()["profit"] = globals()['profit'] - values['Profit and Loss']
        print(tradeId, values['Bid'],values['Pair'], values['Open Price'], price,'PL',pips )  

    return


def openTradesPairs():
    open_Trades_Pairs = set([each['Pair'] for each in openTrades.values()])

    return open_Trades_Pairs


def filterOpenTrades(filter,dictionary):
    filtered = {tradeId: values for tradeId, values in dictionary.items() if filter in values.values()}
    return filtered


# Close previous buys if bids ai sells 
def takeProfitRule(bids,newdfs):
    
    toBuyTrades = []
    toSellTrades = []
    #get all to buy pairs according to bids AI
    for bid, bidPairs in bids.items():
        if (bid == 'Buy' or bid == 'strongBuy'):
            toBuyTrades.extend(bidPairs)
        elif (bid == 'Sell' or bid == 'strongSell'):
            toSellTrades.extend(bidPairs)
    
    open_Trades_Pairs = openTradesPairs()
    
    for eachPair in open_Trades_Pairs:
        filtered = filterOpenTrades(eachPair, openTrades)
        price = newdfs[eachPair].iloc[0]["Price"]
        for tradeId, values in filtered.items():
            pips = (price - values['Open Price'])*10000
            values['Profit and Loss'] = pips*((0.0001/values['Open Price'])*100000)
            if (values['Bid'] == 'Sell' or values['Bid'] == 'strongSell'): 
                closedTrade = openTrades.pop(tradeId)
                closedTrades[tradeId] = closedTrade
                losingTrades.append(tradeId)
 




    #loop to every to buy pairs``
    for eachPair in toBuyTrades:
        filtered = filterOpenTrades(eachPair, openTrades)
        price = newdfs[eachPair].iloc[0]["Price"]
        
        for tradeId, values in filtered:
            pips = (price - values['Open Price'])*10000
            values['Profit and Loss'] = pips
            print(values['Bid'],values['Pair'], values['Open Price'], price,'PL',pips )
            if ((eachPair in values.values() and 'Sell' in values.values() and 'strongSell' in values.values()) or pips > 100):
                closedTrade = openTrades.pop(tradeId)
                closedTrades[tradeId] = closedTrade
                winningTrades.append(tradeId)
        
    open_Trades = openTrades
    #loop to every to buy pairs
    for eachPair in toSellTrades:
        price = newdfs[eachPair].iloc[0]["Price"]

        for tradeId, values in open_Trades.items():
            pips = (price - values['Open Price'])*10000
            values['Profit and Loss'] = pips
            print(values['Bid'],values['Pair'], values['Open Price'], price,'PL',pips )
            if ((eachPair in values.values() and 'Buy' in values.values() and 'strongBuy' in values.values()) or pips < 100):
                closedTrade = openTrades.pop(tradeId)
                closedTrades[tradeId] = closedTrade
                winningTrades.append(tradeId)
        
      
    
   
    return




def computeDailyPf(today, newdfs, bids):
    #get all pairs in open trade
    open_Trades_Pairs = openTradesPairs()
    for pair in open_Trades_Pairs:
        open_trades_according_to_pair = filterOpenTrades(pair, openTrades)
        # trades_according_to_pair_bid = [(tradeId, values) for tradeId, values in trades_according_to_pair if bid in values.values() ]
        price = newdfs[pair].iloc[0]["Price"]
        # each = {tradeId:{'Open Date':startDate, 'Open Price': price,
                # "Pair": pair, 'Lot':lot,'Bid':bid, 'Closing Date':'', 
                # 'Bid Amount':bidAmount, 'Profit and Loss':''}}
        takeProfitStopLossRule(price, open_trades_according_to_pair)
    
   
   
    # takeProfitRule(bids, newdfs)
            

    return 






TIMEFRAME = mt5.TIMEFRAME_M15
start_dt = datetime(2023,1,1)
end_dt = datetime.now()

pairs = pd.ExcelFile("excel/merged.xlsx").sheet_names
source = 'metatrader'
if source == 'metatrader':
    dfs = asyncio.run(getHistorical())
elif source == 'api':
    dfs = { x:pd.read_excel("excel/merged.xlsx",sheet_name=x) for x in pairs}

print(dfs)
date = pd.DataFrame()
date = dfs["EURUSD"]["Date"]
no_of_row = 500
duration = len(date)
tradeId = 0
profit = 0
openTrades= {}
closedTrades = {}
winningTrades = []
losingTrades = []
for i in range(1000): 
    print('Day', i+1)
    today = date.loc[date.index[duration-(7000+i)]]
    newdfs, bids = strategies.technicalAnalysisAI(dfs,today)
##    newdfs, bids = strategies.currenciesIndex(dfs,today)
##    newdfs, bids = strategies.randomBids(dfs,today)
    print(today)
    # print(bids)
    # print(newdf)
    bids = {each:value for each, value in bids.items() if value}
    # opening trades for non empty bids
    if bids:
        print(bids)
        openTrade(bids, today, newdfs)
    print('Daily PL')
    computeDailyPf(today, newdfs, bids)
    
    x = [each for each, value in openTrades.items()]
    y = [each for each, value in closedTrades.items()]
    
    if x:
        print('# of open trades', len(x))
    if y:
        print('# of closed trades', len(y))
    if (len(winningTrades) +len(losingTrades)) > 0:
        ratio = (len(winningTrades)/(len(winningTrades) + len(losingTrades)))*100
        print('Winning Trades Ratio', ratio)
    print('Profit ', profit)
    # print('Losing Trade', losingTrades)

