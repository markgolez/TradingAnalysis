from crypto import *


def bitkub_file_update(ticker, market, df_path):
    ''' update date_price.xlsx historical prices 
    '''
    print('Updating prices for ', ticker)

    df, path = df_path
    df = pd.DataFrame(df)
    start_date = df["Date"][0]
    start_date = start_date + datetime.timedelta(days=1)
    # datetime.datetime(2020, 4, 26, 22, 39, 36, 815417)
    date_now = datetime.datetime.now().date()

    date1 = datetime.date(int(start_date.strftime("%Y")), int(
        start_date.strftime("%m")), int(start_date.strftime("%d")))
    date2 = datetime.date(int(date_now.strftime("%Y")), int(
        date_now.strftime("%m")), int(date_now.strftime("%d")))
    no_of_days = (date2 - date1).days

    if no_of_days > 0:
        newdf = pd.DataFrame()
        newdf['Date'] = pd.date_range(start_date, periods=no_of_days, freq='D')
        if market == 'crypto':
            try:
                newdf['Price'] = newdf.apply(
                    fetch.update_crypto_price, axis=1, args=(ticker,))
            except:
                return

        newdf['Date'] = newdf['Date'].values[::-1]
        # newdf['Date'] = newdf['Date'].dt.strftime('%b-%d-%Y')
        newdf['Price'] = newdf['Price'].values[::-1]
        df = pd.concat([newdf, df])
        df.reset_index(inplace=True)
        df = df.drop(['index'], axis=1)
        save(path, df, ticker)

    print(no_of_days, 'days', ticker, market, 'price updated')

    return df


def bitkub_listing():
    url = "https://api.bitkub.com/api/market/symbols"
    response = requests.get(url)
    dictionary = json.loads(response.text)
    lists = []
    for each in dictionary['result']:
        lists.append(each['symbol'])
    lists = cryptos = [value.split('_')[1] for value in lists]

    return lists


def bitkub_update_tickers():
    tickers = excel_folder_tickers()
    bitkub_tickers = bitkub_listing()
    missing_excel = set(bitkub_tickers)-set(tickers)
    # missing_excel = ['ARKM']
    print(missing_excel)
    to_update = []
    for each in missing_excel:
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


def bitkub_update_ticker():
    tickers = excel_folder_tickers()
    bitkub_tickers = bitkub_listing()
    missing_excel = set(bitkub_tickers)-set(tickers)
    # missing_excel = ['ARKM']
    print(missing_excel)
    to_update = []
    for each in missing_excel:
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


def tickers_notin_file():
    tickers, indicator_path, rsi_path = path_ticker_setup('crypto')
    print(len(tickers))

    bitkub_tickers = bitkub_listing()
    print(len(bitkub_tickers))
    missing = [x for x in bitkub_tickers if x not in tickers]
    print(missing)
    return missing
