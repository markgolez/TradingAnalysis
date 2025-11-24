import pandas as pd
import forexPairs as fp

#df list of pairs where the prediction today and yesterday are buy, sell or neutral
def trade(df):

    df.drop(['Date'],axis=1)
    buy = []
    sell = []
    df = df.reset_index(drop=True)

    for pair in df.columns:
        if df[pair][0] == 'Buy' and df[pair][1] == 'Buy':
            buy.append(pair)
        elif df[pair][0] == 'Sell' and df[pair][1] == 'Sell':
            sell.append(pair)
        else:
            continue

    return (buy, sell)


#forex correlation pair
#comparing the pair A/B and B/C then trading in A/C
def positiveCorrelation(buy_sell):
    
    temp1 = []
    temp2 = []

    # res = [(firstPair, secondPair) for idx, firstPair in enumerate(buy) for secondPair in buy[idx + 1:]]
    for idx, first_pair in enumerate(buy_sell):
        for second_pair in buy_sell[idx+1:]:
            if first_pair[-3:] == second_pair[:3]:
                cur_pair = first_pair[:3] + second_pair[-3:]
                if cur_pair in fp.pairs:
                    temp1.append(cur_pair)
                else:
                    # cur_pair, *other = [each for each in fp.pairs if (first_pair[:3] in each and second_pair[-3:] in each)]
                    cur_pair_flipped = second_pair[-3:] + first_pair[:3]
                    if cur_pair_flipped in fp.pairs:
                        temp2.append(cur_pair_flipped)
                    
            else:
                continue

    return (temp1, temp2)



def negativeCorrelation(buy, sell):
    temp1 = []
    temp2 = []
    for first_pair in buy:
        for second_pair in sell:
            if first_pair[-3:] == second_pair[-3:]:
                cur_pair = first_pair[:3] + second_pair[:3]
                if cur_pair in fp.pairs:
                    temp1.append(cur_pair)
                else:
                    cur_pair_flipped = second_pair[-3:] + first_pair[:3]
                    if cur_pair_flipped in fp.pairs:
                        temp2.append(cur_pair_flipped)
                        

    return (temp1, temp2)




def strength(buy, sell):

    strong_buy = []
    strong_sell = []
    strongBuy, strongSell = positiveCorrelation(buy)
    strong_buy.extend(strongBuy)
    strong_sell.extend(strongSell)
    strongSell, strongBuy = positiveCorrelation(sell)
    strong_buy.extend(strongBuy)
    strong_sell.extend(strongSell)
    strongBuy, strongSell = negativeCorrelation(buy, sell)
    strong_buy.extend(strongBuy)
    strong_sell.extend(strongSell)
        

    strong_buy, strong_sell = set(strong_buy), set(strong_sell)

    return (list(strong_buy), list(strong_sell))






# df = pd.read_csv('excel/forex_predictions.csv')
# buy, sell = trade(df)
# print(buy,sell)
# x = strength(buy, sell)
# print(x)




#     for idx, first_pair in enumerate(buy):
#         for second_pair in buy[idx+1:]:
#             if first_pair[-3:] == second_pair[:3]:
#                 cur_pair = first_pair[:3] + second_pair[-3:]
#                 if cur_pair in fp.pairs:
#                     strong_buy.append(cur_pair)
#                 else:
#                     cur_pair, *other = [each for each in fp.pairs if (first_pair[:3] in each and second_pair[-3:] in each)]
#                     if cur_pair:
#                         strong_sell.append(cur_pair)
#             else:
#                 continue

# ##            print(first_pair, second_pair, cur_pair, 'aBuy')
    
#         for second_pair in sell:
#             if first_pair[-3:] == second_pair[-3:]:
#                 cur_pair = first_pair[:3] + second_pair[:3]
#                 if cur_pair in fp.pairs:
#                     strong_buy.append(cur_pair)
#                 else:
#                     cur_pair, *other = [each for each in fp.pairs if (first_pair[:3] in each and second_pair[-3:] in each)]
#                     if cur_pair:
#                         strong_sell.append(cur_pair)
#             elif first_pair[:3] == second_pair[:3]:
#                 cur_pair = first_pair[-3:] + second_pair[-3:]
#                 strong_sell.append(cur_pair)
# ##                print(first_pair, second_pair, cur_pair, 'sell')
#             else:
#                 continue



#     for first_pair in sell:
#         for second_pair in sell:
#             if first_pair[-3:] == second_pair[:3]:
#                 cur_pair = first_pair[:3] + second_pair[-3:]
#                 strong_sell.append(cur_pair)
# ##                print(first_pair, second_pair, cur_pair, 'dSell')
#             else:
#                 continue
    
#         for second_pair in buy:
#             if first_pair[-3:] == second_pair[-3:]:
#                 cur_pair = first_pair[:3] + second_pair[:3]
#                 strong_sell.append(cur_pair)
# ##                print(first_pair, second_pair, cur_pair, 'eSell')
#             elif first_pair[:3] == second_pair[:3]:
#                 cur_pair = first_pair[-3:] + second_pair[-3:]
#                 strong_buy.append(cur_pair)
# ##                print(first_pair, second_pair, cur_pair, 'fBuy')
#             else:
#                 continue