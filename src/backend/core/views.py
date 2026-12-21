from django.conf import settings
from django.db import connection
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['GET'])
def health(request):
    """Health check: 200 when the API and the database answer, 503 otherwise.

    Used after every deploy (docs/DEPLOY.md, Phase 5) to confirm the app is alive.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        database = 'ok'
    except Exception:  # noqa: BLE001 - any DB failure means "not healthy"
        database = 'error'

    healthy = database == 'ok'
    return Response(
        {
            'status': 'ok' if healthy else 'error',
            'version': settings.APP_VERSION,
            'database': database,
        },
        status=status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
