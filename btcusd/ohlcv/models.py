from django.db import models

class OHLCV(models.Model):
    Datetime = models.DateTimeField(db_index=True)
    Date = models.DateField()
    Time = models.TimeField()
    Time_block = models.IntegerField()  # 1–96
    Open = models.FloatField()
    High = models.FloatField()
    Low = models.FloatField()
    Close = models.FloatField()
    Volume = models.FloatField()

    class Meta:
        ordering = ["Datetime"]

    def __str__(self):
        return f"{self.Datetime} | {self.Close}"