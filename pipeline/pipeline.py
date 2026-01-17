import sys
import pandas as pd
month = sys.argv[1]
df = pd.DataFrame({'Day': [1,2], 'passangers': [3,4]})
df['month'] = month
print(df.head())
df.to_parquet(f'output_{month}.parquet', index=False)
print(f'hello pipeline month={month}')