from django.shortcuts import render
from django.http import JsonResponse
from .utils import URLAnalyzer



def index(request):
    return render(request, 'urlanalyzer/index.html')


def analyze_url(request):
    if request.method == 'POST':
        url = request.POST.get('url', '').strip()
        if not url:
            return JsonResponse({'error': 'URL is required'}, status=400)

        # Add http:// if missing
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        analyzer = URLAnalyzer(url)
        results = analyzer.analyze()
        return JsonResponse(results)

    return JsonResponse({'error': 'Only POST method allowed'}, status=405)