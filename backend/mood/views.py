from django.db.models import Avg, Count, Q
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import MoodLog
from .serializers import MoodLogSerializer

MOOD_LABELS = {
    'very_happy': 'Very Happy',
    'happy': 'Happy',
    'neutral': 'Neutral',
    'sad': 'Sad',
    'very_sad': 'Very Sad'
}


@api_view(['POST'])
def log_mood(request):
    serializer = MoodLogSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({'success': False, 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response({'success': True, 'message': 'Mood logged successfully.'})


@api_view(['GET'])
def insights(request):
    entries = MoodLog.objects.all()[:30]
    if not entries.exists():
        return Response({'success': True, 'insights': {'message': 'No mood records yet. Log your first mood today!'}})

    average_score = entries.aggregate(avg=Avg('mood_score'))['avg']
    positive_count = entries.filter(mood_score__gte=7).count()
    negative_count = entries.filter(mood_score__lte=4).count()
    trend = 'stable'
    if entries.count() >= 2:
        newest = entries.first().mood_score
        oldest = entries.last().mood_score
        if newest > oldest:
            trend = 'improving'
        elif newest < oldest:
            trend = 'downward'

    recent_entries = [
        {
            'mood': MOOD_LABELS.get(entry.mood_key, entry.mood_key),
            'score': entry.mood_score,
            'notes': entry.notes,
            'createdAt': entry.created_at.isoformat() + 'Z'
        }
        for entry in entries[:5]
    ]

    return Response({'success': True, 'insights': {
        'averageScore': round(average_score, 1),
        'positiveCount': positive_count,
        'negativeCount': negative_count,
        'trend': trend,
        'recentEntries': recent_entries
    }})
