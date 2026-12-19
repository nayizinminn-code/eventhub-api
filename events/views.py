from decimal import Decimal, InvalidOperation

from django.db.models import Count
from rest_framework import generics, permissions, serializers

from .models import Event
from .serializers import EventSerializer


def base_queryset():
    return (
        Event.objects
        .select_related('category', 'organizer')
        .annotate(registered_count=Count('registrations'))
    )


class EventListCreateView(generics.ListCreateAPIView):
    """GET: list events (filterable). POST: create an event."""
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = base_queryset()
        params = self.request.query_params

        category = params.get('category')
        if category:
            qs = qs.filter(category__slug=category)

        max_price = params.get('max_price')
        if max_price:
            try:
                qs = qs.filter(price__lte=Decimal(max_price))
            except InvalidOperation:
                raise serializers.ValidationError(
                    {'max_price': 'Enter a valid number.'}
                )

        is_active = params.get('is_active')
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == 'true')

        return qs

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET one, PUT/PATCH update, DELETE remove."""
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = base_queryset()