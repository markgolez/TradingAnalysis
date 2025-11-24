import MetaTrader5 as mt5
from datetime import datetime, timedelta
import pandas as pd
import cbot as cb
import aisklearn as sk
import time
import asyncio


#Get Historical Data
async def fetchHistorical(symbol, timeframe, sma_period):
    bars = mt5.copy_rates_from_pos(symbol, timeframe, 1, sma_period)
    df = pd.DataFrame(bars)[['time','close']]
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.rename(columns = {'time':'Date', 'close':'Price'}, inplace = True) 
    df['Date'] = df['Date'].values[::-1]
    
    return df


async def analyze(symbol, timeframe, sma_period):
    df = await fetchHistorical(symbol, timeframe, sma_period)
    df = cb.main(df)
    df = df.dropna()
    df = sk.sk_learn(df, symbol)  
    if df[0] == 'Buy' and df[1] == 'Buy':
        prediction = 'Buy'
    elif df[0] == 'Sell' and df[1] == 'Sell':
        prediction = 'Sell'
    else:
        prediction = 'Neutral'
               

    return prediction


# function to send a market order
def market_order(symbol, volume, order_type, **kwargs):
    tick = mt5.symbol_info_tick(symbol)
    print('This is tick', tick)
    order_dict = {'buy': 0, 'sell': 1}
    price_dict = {'buy': tick.ask, 'sell': tick.bid}
    point = mt5.symbol_info(symbol).point
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": order_dict[order_type],
        "price": price_dict[order_type],
        "sl": price_dict[pos.type] - 100 * point,
        "tp": price_dict[pos.type] + 100 * point,
        "deviation": DEVIATION,
        "magic": 100,
        "comment": "python market order",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    order_result = mt5.order_send(request)
    print(order_result)

    return order_result


# function to close an order base don ticket id
def close_order(ticket):
    positions = mt5.positions_get()
    

    for pos in positions:
        tick = mt5.symbol_info_tick(pos.symbol)
        type_dict = {0: 1, 1: 0}  # 0 represents buy, 1 represents sell - inverting order_type to close the position
        price_dict = {0: tick.ask, 1: tick.bid}
        

        if pos.ticket == ticket:
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "position": pos.ticket,
                "symbol": pos.symbol,
                "volume": pos.volume,
                "type": type_dict[pos.type],
                "price": price_dict[pos.type],
                "deviation": DEVIATION,
                "magic": 100,
                "comment": "python close order",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            order_result = mt5.order_send(request)
            print(order_result)

            return order_result

    return 'Ticket does not exist'



# ticket=1844573779, time=1691126695, time_msc=1691126695668, time_update=1691126695, 
# time_update_msc=1691126695668, type=1, magic=0, identifier=1844573779, reason=0, volume=0.01, 
# price_open=1.0955300000000001, sl=0.0, tp=0.0, 
# price_current=1.09798, swap=-0.01, profit=-2.45, symbol='EURUSD', comment='', external_id=''





# function to get the exposure of a symbol
def get_exposure(symbol):
    positions = mt5.positions_get(symbol=symbol)
    df = pd.DataFrame(positions)[['time','close']]
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.rename(columns = {'time':'Date', 'close':'Price'}, inplace = True) 
    df['Date'] = df['Date'].values[::-1]
    if positions:
        print('This is positions', positions)
        pos_df = pd.DataFrame(positions, columns=positions[0]._asdict().keys())
        exposure = pos_df['volume'].sum()

        return exposure





if __name__ == '__main__':

    # strategy parameters
    # SYMBOL = "EURUSD"
    VOLUME = 0.1
    TIMEFRAME = mt5.TIMEFRAME_M1
    SMA_PERIOD = 10000
    DEVIATION = 20

    mt5.initialize()
    symbols=mt5.symbols_get()
    while True:
        for s in symbols:
            prediction = asyncio.run(analyze(s.name, TIMEFRAME, SMA_PERIOD))
            
            # calculating account exposure
            # exposure = get_exposure(SYMBOL)
            if direction != 'Neutral':
                market_order(s.name, VOLUME, direction)
            # # trading logic
            # if direction == 'buy':
            #     # if we have a BUY signal, close all short positions
            #     for pos in mt5.positions_get():
            #         if pos.type == 1:  # pos.type == 1 represent a sell order
            #             close_order(pos.ticket)

            #     # if there are no open positions, open a new long position
            #     if not mt5.positions_total():
            #         market_order(SYMBOL, VOLUME, direction)

            # elif direction == 'sell':
            #     # if we have a SELL signal, close all short positions
            #     for pos in mt5.positions_get():
            #         if pos.type == 0:  # pos.type == 0 represent a buy order
            #             close_order(pos.ticket)

            #     # if there are no open positions, open a new short position
            #     if not mt5.positions_total():
            #         market_order(SYMBOL, VOLUME, direction)

            print('time: ', datetime.now())
            # print('exposure: ', exposure)
            # print('last_close: ', last_close)
            # print('sma: ', sma)
            print('signal: ', direction)
            # print('-------\n')

            # update every 1 second
            time.sleep(30)


