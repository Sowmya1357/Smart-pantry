from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def health_check(request):
    """Basic health endpoint confirming the Django REST API scaffold is running."""
    return Response(
        {
            "status": "ok",
            "ai_mode": "fallback",
            "message": "Smart Pantry backend scaffold is running.",
        }
    )
