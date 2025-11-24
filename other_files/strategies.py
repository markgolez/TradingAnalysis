import cbot as cb
import aisklearn as sk
import analysis as an
import currency_index as ci
import pandas as pd
import random



def technicalAnalysis(dfs, startDate):
    # indicator_path, rsi_path= path_ticker_setup("forex",startDate)
    newdfs = {}
    predictions = pd.DataFrame()
    # print(dfs.keys())
    for ticker, df in dfs.items():
        # newdf = df.copy()
        newdf = df.loc[df["Date"] <= startDate,:].copy()
        newdfs[ticker]=newdf.copy()
        # print(newdf)
        newdf = cb.main(newdf)
        # print(newdf)
        prediction = newdf.loc[:,["Bid1"]]
        predictions[ticker] = prediction[:250]
        newdf.insert(4, "AI Predictions", prediction)  
        # rsi.price_rsiSummary(df, ticker, no_of_row,'forex',rsi_path)
        
    predictions.insert(0,'Date',newdf['Date'])
    
    buy, sell = an.trade(predictions)
    strong_buy,strong_sell = an.strength(buy,sell)
    bids = {'Buy': buy, 'Sell': sell,'strongBuy': strong_buy, 'strongSell': strong_sell}
    # x = [values for each, values in bids.items() if values]
    # print(x)



    return (newdfs, bids)



def technicalAnalysisAI(dfs, startDate):
    # indicator_path, rsi_path= path_ticker_setup("forex",startDate)
    newdfs = {}
    predictions = pd.DataFrame()
    # print(dfs.keys())
    for ticker, df in dfs.items():
        # newdf = df.copy()
        newdf = df.loc[df["Date"] <= startDate,:].copy()
        newdfs[ticker]=newdf.copy()
        # print(newdf)
        newdf = cb.main(newdf)
        # print(newdf)
        newdf = newdf.dropna()
        # print(newdf)
        prediction = sk.sk_learn(newdf, ticker)
        predictions[ticker] = prediction[:250]
        newdf.insert(4, "AI Predictions", prediction)  
        # rsi.price_rsiSummary(df, ticker, no_of_row,'forex',rsi_path)
        
    predictions.insert(0,'Date',newdf['Date'])
    
    buy, sell = an.trade(predictions)
    strong_buy,strong_sell = an.strength(buy,sell)
    bids = {'Buy': buy, 'Sell': sell,'strongBuy': strong_buy, 'strongSell': strong_sell}
    # x = [values for each, values in bids.items() if values]
    # print(x)



    return (newdfs, bids)


def currenciesIndex(dfs, startDate):


    newdfs = {ticker: df.loc[df["Date"] <= startDate,:].copy() for ticker, df in dfs.items()}
    # print(newdfs)
    # exit()
    pairs =  [pair for pair in dfs.keys()]
    currency_index = ci.cur_index(newdfs, 500, 'forex')
    predictions = ci.analyze(pairs, currency_index,'forex')
    # print(predictions)
    buy, sell = an.trade(predictions)
    strong_buy,strong_sell = an.strength(buy,sell)
    bids = {'Buy': buy, 'Sell': sell,'strongBuy': strong_buy, 'strongSell': strong_sell}

    return (newdfs, bids)


def randomBids(dfs, startDate):
     
    newdfs = {ticker: df.loc[df["Date"] <= startDate,:].copy() for ticker, df in dfs.items()}
    pairs =  [pair for pair in dfs.keys()]
    buy = random.choices(pairs, k=3) 
    sell = random.choices(pairs, k=3)
    strong_buy,strong_sell = an.strength(buy,sell)
    bids = {'Buy': buy, 'Sell': sell,'strongBuy': strong_buy, 'strongSell': strong_sell}
    
    return (newdfs, bids)