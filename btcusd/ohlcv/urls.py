from django.urls import path
from .views import get_ohlcv

urlpatterns = [
    path('get_ohlcv/', get_ohlcv, name='get_ohlcv'),
]