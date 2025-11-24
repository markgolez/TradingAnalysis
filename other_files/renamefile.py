import shutil
import os
import os.path
path = 'excel/crypto_prices/'

tickers = os.listdir(path)
for i in tickers:
    x=i
    x = x.split('_')
    x = x[0]
    # x = x.split(' ')
    # x = x[0]
    # x = x.replace('_',"")
    os.rename(path+i,path+x+'.xlsx')



# def main():
#     for crypto in tickers:
#         crypto_path = path+crypto
#         try:
#             # Create target Directory
#             os.mkdir(crypto_path)
#             print("Directory " , path ,  " Created ") 
#         except FileExistsError:
#             pass
#             print("Directory " , path ,  " already exists")

#         crypto_rsi = crypto + " rsi.png"
#         for dirpath, dirnames, filenames in os.walk(r".\rsi"):
#             for filename in [f for f in filenames if f == crypto_rsi]:
#                 src_path = os.path.join(dirpath, filename)
#                 shutil.copy(src_path, crypto_path)
#                 renamed = crypto_path + '/' +  src_path[6:].replace("\\" , ".")
#                 renamed = renamed.replace('crypto.',"")
#                 new_crypto_path = crypto_path + '/'  + crypto_rsi
#                 print('src_path', src_path)
#                 print('crypto_path',crypto_path)
#                 print('renamed',renamed)
#                 if not os.path.isfile(renamed):
#                     os.rename(new_crypto_path,renamed)

# main()
