from .models import OHLCV

def bulk_insert_from_df(df):
    records = [
        OHLCV(
            Datetime=row["datetime"],
            Date=row["date"],
            Time=row["time"],
            Time_block=row["time_block"],
            Open=row["Open"],
            High=row["High"],
            Low=row["Low"],
            Close=row["Close"],
            Volume=row["Volume"],
        )
        for _, row in df.iterrows()
    ]
    OHLCV.objects.bulk_create(records, batch_size=5000, ignore_conflicts=True)