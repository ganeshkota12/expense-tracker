import hmac

from django.conf import settings


def api_key_configured():
    return bool(getattr(settings, "EXPENSE_API_KEY", ""))


def api_key_valid(request):
    expected = getattr(settings, "EXPENSE_API_KEY", "")
    if not expected:
        return False
    provided = request.headers.get("X-API-Key", "")
    return hmac.compare_digest(provided.encode(), expected.encode())
