from setup import *
from crypto import file_update
import os
# from ..cbot import main as cb

# ticker = os.listdir('excel/crypto_prices/')
# print(ticker)
ticker = 'ADA'
path = 'excel/bitkub_prices/'+ticker+'.xlsx'

df = read_file(path)
print(df)
df = file_update(ticker, 'bitkub', df, path)
# df = cb.main(df)
print(df)
