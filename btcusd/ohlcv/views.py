from django.http import JsonResponse
from .models import OHLCV

def get_ohlcv(request):
    start = request.GET.get("start")
    end = request.GET.get("end")

    qs = OHLCV.objects.all()
    if start and end:
        qs = qs.filter(Datetime__range=[start, end])

    data = list(qs.values(
        "Datetime","Date","Time","Time_block","Open","High","Low","Close","Volume"
    ))
    return JsonResponse(data, safe=False)