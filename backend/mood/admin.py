from django.contrib import admin
from .models import MoodLog

@admin.register(MoodLog)
class MoodLogAdmin(admin.ModelAdmin):
    list_display = ('mood_key', 'mood_score', 'created_at')
    list_filter = ('mood_key', 'mood_score', 'created_at')
    search_fields = ('notes',)
