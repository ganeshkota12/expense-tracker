import json
import os

from django.contrib.auth.models import User
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .autocategory import categorize
from .models import Expense


@csrf_exempt
@require_POST
def add_transaction(request):
    # Simple shared key so only your phone or app can post
    if request.headers.get("X-API-Key") != os.environ.get("EXPENSE_API_KEY", "dev-key-123"):
        return JsonResponse({"error": "unauthorized"}, status=401)

    try:
        data = json.loads(request.body)
        amount = float(data["amount"])
        merchant = data["merchant"]
        username = data["username"]
    except (KeyError, ValueError, json.JSONDecodeError):
        return JsonResponse({"error": "amount, merchant and username are required"}, status=400)

    user = User.objects.filter(username=username).first()
    if user is None:
        return JsonResponse({"error": "user not found"}, status=404)

    category = categorize(merchant)
    expense = Expense.objects.create(
        amount=amount,
        content=merchant,
        category=category,
        source="PhonePe",
        date=timezone.now(),
        owner=user,
    )
    return JsonResponse({"id": expense.pk, "category": category}, status=201)