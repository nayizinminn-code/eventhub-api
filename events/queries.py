from decimal import Decimal

from django.db.models import Count, F, Q

from .models import Event


def cheap_or_webdev_events():
    """Events with price < $50.00 OR category slug 'web-dev' (Q objects)."""
    return Event.objects.filter(
        Q(price__lt=Decimal('50.00')) | Q(category__slug='web-dev')
    )


def over_capacity_events():
    """Events where registered attendees exceed max_capacity (F expression)."""
    return (
        Event.objects
        .annotate(registered_count=Count('registrations'))
        .filter(registered_count__gt=F('max_capacity'))
    )