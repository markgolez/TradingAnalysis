import pandas as pd
import os


path1 = 'excel/prices/'
path2 = 'excel/pricess/'
tickers = os.listdir('excel/prices/')    
# tickers = [pair.rsplit('.', 1)[0] for pair in tickers]
for each in ['EURUSD.xlsx']:
    df1 = path1+each
    df1 = pd.read_excel(df1)
    df2 = path2+each
    df2 = pd.read_excel(df2)
    each = each.rsplit('.',1)[0]
    print(each)
    print(df1)
    print(df2)
