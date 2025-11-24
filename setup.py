from datetime import datetime
import pandas as pd
import os
from fetch_data import *


def save(path, df, sheetName):
    if isinstance(df, pd.DataFrame):
        df.to_excel(path, sheet_name=sheetName, index=False)


def read_file(path):
    df = pd.read_excel(path)

    return (df)


def path_ticker_setup(market):

    today = datetime.now().date()
    path = 'rsi/'+str(today)
    compiled = 'compiled/'

    try:
        # Create target Directory
        os.mkdir(path)
        # print("Directory " , path ,  " Created ")
    except FileExistsError:
        pass
        # print("Directory " , path ,  " already exists")

    try:
        # Create target Directory
        os.mkdir(path+'/bitkub')
        os.mkdir(path+'/crypto')
        os.mkdir(path+'/forex')

        # print("Directory " , path ,  " Created ")
    except FileExistsError:
        pass
        # print("Directory " , path ,  " already exists")

    if market == 'crypto':
        tickers = os.listdir('excel/crypto_prices/')
        tickers = [x.split('.') for x in tickers]
        tickers = [x[0] for x in tickers]
        indicator_path = 'excel/crypto_indicators/'
        rsiPath = path + '/crypto/'
    elif market == 'forex':
        # dfs = asyncio.run(backtesting.getHistorical())

        tickers = os.listdir('excel/prices/')
        tickers = [pair.rsplit('.', 1)[0] for pair in tickers]
        indicator_path = 'excel/indicators/'
        rsiPath = path + '/forex/'
        print(tickers)

    elif market == 'bitkub':

        tickers = bitkub_listing()
        # missing_excel = ['ARKM']
        tickers = [pair.rsplit('.', 1)[0] for pair in tickers]
        indicator_path = 'excel/bitkub_indicators/'
        rsiPath = path + '/bitkub/'
        print(tickers)

    return (tickers, indicator_path, rsiPath)
