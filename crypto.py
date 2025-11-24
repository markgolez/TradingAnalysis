import datetime as dt
import pandas as pd
from pandas import ExcelWriter
import numpy as np
import fetch_data as fetch
import xlrd
import threading
import predict
import aisklearn as sk
import cbot as cb
import rsi
import os
import currency_index as cur
import json
import asyncio
import requests
from time import sleep
from setup import *
# import backtesting


def file_update(ticker, market, df, path):
    ''' update date_price.xlsx historical prices
    '''

    df = pd.DataFrame(df)
    start_date = df["Date"][0].date()
    start_date = start_date + dt.timedelta(days=1)
    # datetime.datetime(2020, 4, 26, 22, 39, 36, 815417)
    date_now = dt.datetime.now().date()

    date1 = dt.date(int(start_date.strftime("%Y")), int(
        start_date.strftime("%m")), int(start_date.strftime("%d")))
    date2 = dt.date(int(date_now.strftime("%Y")), int(
        date_now.strftime("%m")), int(date_now.strftime("%d")))
    no_of_days = (date2 - date1).days

    if no_of_days > 0:
        print('Updating prices for ', ticker, ' from ', start_date)
        newdf = pd.DataFrame()
        newdf['Date'] = pd.date_range(start_date, periods=no_of_days, freq='D')
        if market == 'crypto':
            newdf['Price'] = newdf.apply(
                fetch.update_crypto_price, axis=1, args=(ticker,))

        elif market == 'bitkub':

            year = start_date.year
            month = start_date.month
            day = start_date.day
            each = (ticker, year, month, day)
            newdf = fetch.bitkub_api(each)

        elif market == 'forex' or 'intraday':
            newdf = fetch.update_forex_price(newdf, ticker, market)

        if isinstance(newdf, pd.DataFrame):
            newdf['Date'] = newdf['Date'].values[::-1]
            # newdf['Date'] = newdf['Date'].dt.strftime('%b-%d-%Y')
            newdf['Price'] = newdf['Price'].values[::-1]
            df = pd.concat([newdf, df])
            df.reset_index(inplace=True)
            df = df.drop(['index'], axis=1)

            save(path, df, ticker)
            print(len(newdf), 'days', ticker, market, 'price updated')
        else:
            print('No new data for ', ticker, market)

    return df


def start(no_of_rows, market, tickers, indicator_path, rsi_path, bitkub):
    print('Number of tickers to update: ', len(tickers))
    predictions = pd.DataFrame() if market == 'forex' or 'intraday' else {}
    for idx, ticker in enumerate(tickers):
        print('Ticker ', idx + 1, ' out of ', len(tickers))
        if market == 'crypto':
            price_path = 'excel/crypto_prices/'+ticker+'.xlsx'
            print("Reading File for ", ticker)
            df = read_file(price_path)

        if market == 'forex':
            price_path = 'excel/prices/'+ticker+'.xlsx'
            print("Reading File for ", ticker)
            df = read_file(price_path)

        if market == 'bitkub':

            price_path = 'excel/bitkub_prices/'+ticker+'.xlsx'
            if os.path.exists(price_path):
                print("Reading File for ", ticker)
                df = read_file(price_path)
                print('from file')
            elif not os.path.exists(price_path):
                print('Adding new ticker ', ticker)
                year = 2010
                month = 1
                day = 1
                to_fetch = (ticker, year, month, day)
                df = fetch.bitkub_api(to_fetch)
                if isinstance(df, pd.DataFrame):
                    df = df[::-1]
                    save(price_path, df, ticker)

        if isinstance(df, pd.DataFrame) and len(df) > 60:
            df = file_update(ticker, market, df, price_path)
            print('Done updating prices for ', ticker)
            if len(df) >= 250:
                upperBound = 250
            elif len(df) >= 180:
                upperBound = len(df)
            try:
                df = cb.main(df)
                df = df.dropna()
                prediction = sk.sk_learn(df, ticker)
                predictions[ticker] = prediction[:upperBound]

                prediction_df = pd.DataFrame(
                    {'AI Predictions': prediction}, index=df.index)
                df = pd.concat([df, prediction_df], axis=1)

                # De-fragment the DataFrame
                df = df.copy()

                # Optional: reorder columns if needed
                cols = list(df.columns)
                cols.insert(4, cols.pop(cols.index("AI Predictions")))
                df = df[cols]

                pred_path = indicator_path + ticker + '.csv'
                df.to_csv(pred_path, index=False, date_format='%m-%d-%Y')

                rsiPath = rsi_path + ticker + ' rsi.png'
                print(rsiPath)
                rsi.price_rsiSummary(df, ticker, no_of_rows, market, rsiPath)
            except:
                pass
        else:
            print(df)

    print(predictions)
    if isinstance(predictions, pd.DataFrame):
        predictions.insert(0, 'Date', df['Date'])
    bids = predict.trade(predictions)
    pred_path = 'excel/forex_predictions.csv'
    predictions.to_csv(pred_path, index=False, date_format='%m-%d-%Y')

    return


def excel_folder_tickers():
    ticker = os.listdir('excel/bitkub_prices/')
    ticker = [x.split('.') for x in ticker]
    tickers = [x[0] for x in ticker]

    return tickers


def bitkub_update_tickers():

    bitkub_tickers = bitkub_listing()

    to_update = []
    for each in bitkub_tickers:
        year = 2010
        month = 1
        day = 1
        to_update.append((each, year, month, day))
    prices = {}
    for each in to_update:
        ticker, *_ = each
        prices[ticker] = fetch.bitkub_api(each)
        if isinstance(prices[ticker], pd.DataFrame):
            path = 'excel/bitkub_prices/'+ticker+'.xlsx'
            save(path, prices[ticker], ticker)
            sleep(3)
        else:
            print(prices[ticker])
    print(prices)

    update_('bitkub')


def tickers_notin_file():
    tickers, indicator_path, rsi_path = path_ticker_setup('crypto')
    print(len(tickers))

    bitkub_tickers = bitkub_listing()
    print(len(bitkub_tickers))
    missing = [x for x in bitkub_tickers if x not in tickers]
    print(missing)
    return missing


def main(no_of_rows, market, bitkub=False):

    tickers, indicator_path, rsi_path = path_ticker_setup(market)
    start(no_of_rows, market, tickers, indicator_path, rsi_path, bitkub)
    if market == 'forex':
        cur.main2()


def create_excel(ticker, start_date):
    try:
        data = fetch.cryptocompare.get_historical_price(
            ticker, 'USD', start_date)
        price = data[ticker]['USD']
        while price == 0:
            start_date = start_date + datetime.timedelta(days=1)
            print(start_date)
            data = fetch.cryptocompare.get_historical_price(
                ticker, 'USD', start_date)
            price = data[ticker]['USD']
            print(price)

        df = pd.DataFrame({'Date': [start_date], 'Price': [price]})
        path = 'excel/crypto_prices/'+ticker+'.xlsx'
        df_path = (df, path)

        df = file_update(ticker, 'crypto', df_path)
        print('Done adding ', ticker)

    except Exception as e:
        print(e)


def update_(*args):
    '''
        'crypto', 'forex',...
    '''
    for arg in args:
        main(1000, arg)


def add_new_coin(*args):
    '''
        add_new_coin(('BTC',YYYY,MM,DD))
    '''
    tickers, indicator_path, rsi_path = path_ticker_setup('crypto')
    for arg in args:
        if arg not in tickers:
            print('Adding ', arg[0])
            start_date = datetime.datetime(
                arg[1], arg[2], arg[3], 22, 39, 36, 815417)
            create_excel(arg[0], start_date)


def single_crypto_update(coin):
    tickers, indicator_path, rsi_path = path_ticker_setup('crypto')
    tickers = [coin]
    start(500, 'crypto', tickers, indicator_path, rsi_path, bitkub=False)


def crypto_batch_update(*args):
    for arg in args:
        single_crypto_update(arg)


# main(1000, 'crypto')
main(1000, 'bitkub')
# main(1000, 'forex')
