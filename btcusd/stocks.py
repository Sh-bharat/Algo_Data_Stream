import pandas as pd
from ohlcv.utils import bulk_insert_from_df
df = pd.read_parquet("/Users/raman/Desktop/STOCKS/btcusd/btcusd_1-min_data_converted.parquet")
df["datetime"] = pd.to_datetime(df["datetime"])
df = df.set_index("datetime")
df = df.resample("15min").agg({
    "Open": "first",
    "High": "max",
    "Low": "min",
    "Close": "last",
    "Volume": "sum"
}).dropna()
df = df.reset_index()
df["date"] = df["datetime"].dt.date
df["time"] = df["datetime"].dt.time
df["time_block"] = df["datetime"].dt.hour * 4 + (df["datetime"].dt.minute // 15) + 1
df = df[["datetime","date", "time", "time_block", "Open", "High", "Low", "Close", "Volume"]]
bulk_insert_from_df(df)