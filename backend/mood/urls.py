from django.urls import path
from .views import log_mood, insights

urlpatterns = [
    path('log-mood/', log_mood, name='log_mood'),
    path('insights/', insights, name='insights'),
]
