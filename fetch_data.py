from datetime import datetime
from time import sleep
import pandas as pd
from forex_python.bitcoin import BtcConverter
import datetime
import cryptocompare
from forex_python.converter import get_rate, CurrencyRates
import json
import time
import calendar
import requests
from datetime import timezone, datetime, timedelta
c = CurrencyRates()
b = BtcConverter()
# return current price


def current_price():
    '''input: currency pair
       output: current price of the input currency pair
    '''
    date_now = datetime.datetime(2010, 7, 24, 19, 39, 36, 815417)
    # get_rate(pair[:3], pair[-3:], date_now)
    rate = b.get_previous_price('USD', date_now)

    return rate


def cryptocompare_api(newdf, crypto):

    success = False
    while success == False:
        try:
            data = cryptocompare.get_historical_price(
                crypto, 'USD', newdf['Date'])
            rate = data[crypto]['USD']
            # rate = b.get_previous_price('USD', newdf['Date'])
            success = True
        except:
            sleep(5)
            success = True

    sleep(5)

    return rate


def bitkub_listing():
    url = "https://api.bitkub.com/api/market/symbols"
    response = requests.get(url)
    dictionary = json.loads(response.text)
    lists = []
    for each in dictionary['result']:
        lists.append(each['symbol'])
    lists = cryptos = [value.split('_')[1] for value in lists]

    return lists


def bitkub_api(each):
    crypto, year, month, day = each
    base_url = "https://api.bitkub.com/tradingview/history"
    symbol = crypto + "_THB"
    resolution = "1D"
    to = datetime.now()
    first = datetime(year, month, day)

    # Convert datetime to Unix timestamp
    first = int(first.timestamp())
    to = int(to.timestamp())

    # Construct the URL
    url = f"{base_url}?symbol={symbol}&resolution={resolution}&from={first}&to={to}"

    try:
        response = requests.get(url, timeout=10)  # Timeout in seconds
        dictionary = json.loads(response.text)  # Parse the JSON response
        status = dictionary.pop('s')  # Pop status value
        response.raise_for_status()  # Raise an error if the status code is not 200

    except requests.exceptions.Timeout:
        print("The request timed out. Please try again later.")
        status = 'timeout'  # Set status in case of timeout

    except requests.exceptions.HTTPError as e:
        print(f"HTTP error occurred: {e}")
        status = 'http_error'  # Set status in case of HTTP error

    except json.JSONDecodeError:
        print("Failed to parse the JSON response. Invalid JSON format.")
        status = 'json_decode_error'  # Set status in case of JSON decode error

    except KeyError:
        print("'s' key not found in the response data.")
        status = 'key_error'  # Set status in case of missing key

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        status = 'unexpected_error'  # Set status for unexpected errors

    except requests.RequestException as e:
        print(f"Error fetching data: {e}")
        status = 'request_exception'  # Set status in case of request exception

    if status == 'ok':

        date = dictionary.pop("t")
        date = pd.to_datetime(date, unit='s')
        price = dictionary.pop("c")
        data_dict = {"Date": date, "Price": price}
        newdf = pd.DataFrame(data_dict)
        # reversed_df = newdf.iloc[::-1].reset_index(drop=True)
        # print(reversed_df)
        return newdf  # Return reversed_df if status is ok
    else:
        return status  # Return the error status if not 'ok'

    # return response.text


# return crypto updated date and price
def update_crypto_price(newdf, crypto):
    rate = cryptocompare_api(newdf, crypto)
    # https://min-api.cryptocompare.com/data/v2/histoday?fsym=BTC&tsym=USD&limit=7

    return rate


# return forex updated date and price
def update_forex_price(newdf, pair, market):
    '''input: list of dates to update price and currency pair
       output: price and dates
    '''

    success = False
    limit = len(newdf['Date'])

    if market == 'forex':
        base_url = "https://min-api.cryptocompare.com/data/v2/histoday"
    elif market == 'intraday':
        base_url = "https://min-api.cryptocompare.com/data/v2/histohour"

    url = f"{base_url}?fsym={pair[:3]}&tsym={pair[-3:]}&limit={limit}"

    while success == False:
        try:
            response = requests.get(url)
            dictionary = json.loads(response.text)
            data_list = dictionary['Data']['Data']
            open_values = [item['open'] for item in data_list]
            time_values = [item['time'] for item in data_list]

            # Convert Unix timestamps to datetime
            time_datetimes = [datetime.datetime.fromtimestamp(
                t, tz=timezone.utc) for t in time_values]

            # Create a DataFrame
            newdf = pd.DataFrame({
                'Date': time_datetimes,
                'Price': open_values
            })

            return newdf

        except requests.RequestException as e:
            print(f"Error fetching forex data: {e}")
            return None
