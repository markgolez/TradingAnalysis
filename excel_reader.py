import openpyxl
import pandas as pd

def read_excel_file(file_path):
    df = pd.read_excel(file_path)
    data = df.values.tolist()
    return data

def write_excel_file(file_path, data):
    df = pd.DataFrame(data)
    
    # print(df)
    # print(data)
    new = pd.concat([data, df])
    print(new)
    new.to_excel(file_path, index=False)
# Example usage
file_path = "D:\complete working backup2\excel\XRP_date_price.xlsx"

# Read from Excel
read_data = read_excel_file(file_path)
df = pd.read_excel(file_path)

print(df)
# for row in read_data:
#     print(row)

# Write to Excel
write_data =pd.DataFrame([
    ["Nam", "Ag", "Cit"],
    ["John Doe", 25, "New York"],
    ["Jane Smith", 30, "London"],
    ["Bob Johnson", 35, "Paris"]
])

write_excel_file(file_path, write_data)
print("Data written to Excel.")
