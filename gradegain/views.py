from django.http import JsonResponse

def health_check(request):
    """
    Minimal health check endpoint.
    """
    return JsonResponse({"status": "ok"})
