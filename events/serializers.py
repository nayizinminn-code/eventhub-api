from rest_framework import serializers

from .models import Category, Event


class EventSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(
        slug_field='slug', queryset=Category.objects.all()
    )
    organizer_email = serializers.ReadOnlyField(source='organizer.email')
    registered_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'category', 'organizer_email',
            'price', 'max_capacity', 'location', 'event_date',
            'is_active', 'registered_count', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_registered_count(self, obj):
        if hasattr(obj, 'registered_count'):
            return obj.registered_count
        return obj.registrations.count()

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("max_capacity must be at least 1.")
        return value