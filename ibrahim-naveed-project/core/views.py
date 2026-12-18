from django.http import HttpResponse
from django.shortcuts import render


def home_view(request):
    return render(request, 'core/home.html')


def healthz_view(request):
    return HttpResponse('ok', content_type='text/plain')


def error_403_view(request, exception=None):
    return render(request, 'errors/403.html', status=403)


def error_404_view(request, exception=None):
    return render(request, 'errors/404.html', status=404)


def error_500_view(request):
    return render(request, 'errors/500.html', status=500)
