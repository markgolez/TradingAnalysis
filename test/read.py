import os
import pandas as pd


def reader():

    pairs = os.listdir('excel/prices/')
    pairs = ['BTC']  # [x.rsplit('.', 1)[0] for x in pairs]
    no_of_rows = 1000  # int(input('Please enter number of days to graph: '))
    market = 'crypto'
    for sheet in pairs:
        path = 'excel/prices/'+sheet+'.xlsx'
        df = pd.read_excel(path, sheet_name=sheet)

    return df
