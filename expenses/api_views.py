import json

from django.contrib.auth.models import User
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .api_auth import api_key_configured, api_key_valid
from .autocategory import categorize
from .models import Expense
from .notification_parser import parse_notification


def _payload(request):
    try:
        data = json.loads(request.body or b"{}")
        if isinstance(data, dict):
            return data
    except ValueError:
        pass
    return request.POST.dict()


@csrf_exempt
@require_POST
def add_transaction(request):
    if not api_key_configured():
        return JsonResponse({"error": "API disabled: EXPENSE_API_KEY not set"}, status=503)
    if not api_key_valid(request):
        return JsonResponse({"error": "unauthorized"}, status=401)

    data = _payload(request)
    username = str(data.get("username", "")).strip()
    text = str(data.get("text") or "").strip()
    title = str(data.get("title") or "").strip()

    if text or title:
        # Raw SMS / notification text from the phone
        print(f"[PhonePe] title={title!r} text={text!r}")
        parsed = parse_notification(text, title)
        if parsed is None:
            return JsonResponse({"skipped": "not an outgoing payment"}, status=200)
        amount, merchant = parsed
    else:
        # Structured request: {amount, merchant, username}
        try:
            amount = float(data["amount"])
            merchant = str(data["merchant"]).strip()
        except (KeyError, ValueError, TypeError):
            return JsonResponse({"error": "send amount + merchant, or message text"}, status=400)
        if amount <= 0 or not merchant:
            return JsonResponse({"error": "amount must be positive and merchant not empty"}, status=400)

    user = User.objects.filter(username=username).first()
    if user is None:
        return JsonResponse({"error": "user not found"}, status=404)

    category = categorize(merchant, user)
    expense = Expense.objects.create(
        amount=amount,
        content=merchant[:100],
        category=category,
        source="PhonePe",
        date=timezone.now(),
        owner=user,
    )
    return JsonResponse(
        {"id": expense.pk, "amount": amount, "merchant": merchant, "category": category},
        status=201,
    )
