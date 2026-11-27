import json

from django.contrib.auth.models import User
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .api_auth import api_key_configured, api_key_valid
from .autocategory import categorize
from .models import Expense


@csrf_exempt
@require_POST
def add_transaction(request):
    # Key comes from settings.EXPENSE_API_KEY (env var; dev fallback only when DEBUG=True)
    if not api_key_configured():
        return JsonResponse({"error": "API disabled: EXPENSE_API_KEY not set"}, status=503)
    if not api_key_valid(request):
        return JsonResponse({"error": "unauthorized"}, status=401)

    try:
        data = json.loads(request.body)
        amount = float(data["amount"])
        merchant = str(data["merchant"]).strip()
        username = data["username"]
    except (KeyError, ValueError, TypeError):
        return JsonResponse({"error": "amount, merchant and username are required"}, status=400)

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
    return JsonResponse({"id": expense.pk, "category": category}, status=201)
