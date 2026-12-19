from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = 'categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class EventManager(models.Manager):
    def active_with_details(self):
        """All active events, with category, organizer and attendees
        loaded in 2 queries instead of 1 + 3N."""
        return (
            self.get_queryset()
            .filter(is_active=True)
            .select_related('category', 'organizer')
            .prefetch_related('attendees')
        )


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='events'
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='organized_events'
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through='Registration',
        related_name='registered_events', blank=True
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_capacity = models.PositiveIntegerField(default=100)
    location = models.CharField(max_length=200, blank=True)
    event_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventManager()

    class Meta:
        ordering = ['event_date']

    def __str__(self):
        return self.title


class Registration(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='registrations'
    )
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='registrations'
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'event'], name='unique_user_event_registration'
            )
        ]

    def __str__(self):
        return f"{self.user.email} -> {self.event.title}"