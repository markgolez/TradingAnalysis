from tkinter import ttk
import tkinter as tk
import shutil
import os
import numpy as np
import matplotlib.pyplot as plt
from pandas.plotting import register_matplotlib_converters
from pandas import ExcelWriter
import pandas as pd
import threading
import analysis as an
import time
import datetime
start1 = time.perf_counter()
start2 = time.process_time()
start3 = datetime.datetime.now()


# import polynom as po


no_of_rows = 250  # int(input('Please enter number of days to graph: '))
predictions = pd.DataFrame()
today = start3.date()
rsi_dir = 'rsi/'+str(today)+'/forex/'
NORM_FONT = ("Helvetica", 10)
new_start3 = str(start3)
new_start3 = new_start3.replace(":", "'")
pairs = os.listdir('excel/prices/')
sheets = [x.rsplit('.', 1)[0] for x in pairs]
# print('Pairs to update:\n',sheets)
# print('Total sheets to update: ', len(sheets))


def mkdir(path):
    try:
        # Create target Directory
        os.mkdir(path)
        print("Directory ", path,  " Created ")
    except FileExistsError:
        print("Directory ", path,  " already exists")


def transfered(bid, path):

    mkdir(path)
    for each in bid:
        # filenames = [x+' rsi.png' for x in each]
        for x in each:
            old_path = rsi_dir + x + ' rsi.png'
            print(old_path)
            new_path = path + x + ' rsi ' + new_start3 + '.png'
            print(new_path)
            try:
                shutil.copyfile(old_path, new_path)
            except:
                print(x, "doesn't exist")

    return


def transfer(strong_buy, strong_sell, buy, sell):

    if len(strong_buy) != 0 or len(strong_sell) != 0:
        path = 'rsi/strongBid/'
        bid = [strong_buy, strong_sell]
        transfered(bid, path)

    if len(buy) != 0 or len(sell) != 0:
        path = 'rsi/bid/'
        bid = [buy, sell]
        transfered(bid, path)

    return


def popupmsg(msg):
    popup = tk.Tk()
    popup.wm_title("!")
    label = ttk.Label(popup, text=msg, font=NORM_FONT)
    label.pack(side="top", fill="x", pady=10)
    B1 = ttk.Button(popup, text="Close", command=popup.destroy)
    B1.pack()
    popup.mainloop()


def trade(predictions):
    buy, sell = an.trade(predictions)
    print('Buy', buy)
    print('Sell', sell)
    strong_buy, strong_sell = an.strength(buy, sell)
    print(strong_buy)
    print(strong_sell)
    transfer(strong_buy, strong_sell, buy, sell)
    bids = {'Strong buy': strong_buy,
            'Strong sell': strong_sell, 'Buy': buy, 'Sell': sell}
    bids_key = list(bids.keys())
    msg = ''
    for each in bids_key:
        if len(bids[each]) != 0:
            s = ', '.join(bids[each])
            msg = msg + each + ': '+s+'\n'
    # popupmsg(msg)

    return bids

# df = pd.read_csv('excel/forex_predictions.csv')
# trade(df)
