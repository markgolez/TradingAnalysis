# import os

# read_dir = os.listdir('rsi')

# print(read_dir)

pattern   = "BTC rsi.png"

import shutil
import os
import os.path




def path_set_up(market):

    if market == 'crypto':
        path = './compiled/'
        ticker = os.listdir('excel/crypto_prices/')
    elif market == 'forex':
        path = './compiledForex/'
        ticker = os.listdir('excel/prices/')

    ticker = [x.split('.') for x in ticker]

    tickers = [x[0] for x in ticker]

    return (tickers, path)


def main(market):
    tickers, path = path_set_up(market)
    for ticker in tickers:
        ticker_path = path+ticker
        try:
            # Create target Directory
            os.mkdir(ticker_path)
            print("Directory " , path ,  " Created ") 
        except FileExistsError:
            pass
            print("Directory " , path ,  " already exists")

        ticker_rsi = ticker + " rsi.png"
        for dirpath, dirnames, filenames in os.walk(r".\rsi"):
            for filename in [f for f in filenames if f == ticker_rsi]:
                src_path = os.path.join(dirpath, filename)
                shutil.copy(src_path, ticker_path)
                renamed = ticker_path + '/' +  src_path[6:].replace("\\" , ".")
                renamed = renamed.replace('ticker.',"")
                new_ticker_path = ticker_path + '/'  + ticker_rsi
                print('src_path', src_path)
                print('ticker_path',ticker_path)
                print('renamed',renamed)
                if not os.path.isfile(renamed):
                    os.rename(new_ticker_path,renamed)

main('crypto')
