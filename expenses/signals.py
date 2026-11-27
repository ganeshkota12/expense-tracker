from django.db.models.signals import pre_save
from django.dispatch import receiver

from .autocategory import remember_rule
from .models import Expense


@receiver(pre_save, sender=Expense)
def learn_category_correction(sender, instance, raw=False, **kwargs):
    """When a PhonePe expense's category is edited, remember merchant -> category."""
    if raw or not instance.pk:
        return
    old = Expense.objects.filter(pk=instance.pk).first()
    if old is None or old.source != "PhonePe":
        return
    if instance.category and old.category != instance.category:
        remember_rule(instance.owner, old.content, instance.category)
