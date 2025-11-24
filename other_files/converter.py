import shutil
import os
import os.path
import csv
from openpyxl import Workbook
import pandas as pd

path = 'excel/csv prices/'

tickers = os.listdir(path)

def convert_csv_to_xlsx(filename):
    x = filename.split('.')
    x = x[0]  
    x = x.split('/')
    x = x[-1] 
    # reading the csv file
    df = pd.read_csv(filename)

    # creating an output excel file
    df = pd.DataFrame(df)
    df = df[['Date','Price']]
    df[['Date']] = df[['Date']].apply(pd.to_datetime)
    print(x)
    df.to_excel('excel/prices/'+x+'.xlsx', sheet_name=x, index=False)

   
   
   
   
   
   
   
   
   
   
   
   
   
    # wb = Workbook()
    # sheet = wb.active

    # CSV_SEPARATOR = ","

    # with open(filename) as f:
    #     reader = csv.reader(f)
    #     for r, row in enumerate(reader):
    #         for c, col in enumerate(row):
    #             for idx, val in enumerate(col.split(CSV_SEPARATOR)):
    #                 cell = sheet.cell(row=r+1, column=idx+1)
    #                 cell.value = val

    # wb.save(x+".xlsx")

for each in ['AUDUSD.csv']:
    convert_csv_to_xlsx(path+each)