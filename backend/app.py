import logging
import os
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from db import create_database, create_tables, get_connection

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

app = Flask(
    __name__,
    static_folder='../frontend',
    static_url_path='',
    template_folder='../frontend'
)

MOOD_LABELS = {
    'very_happy': 'Very Happy',
    'happy': 'Happy',
    'neutral': 'Neutral',
    'sad': 'Sad',
    'very_sad': 'Very Sad'
}


db_initialized = False


@app.before_request
def ensure_database_initialized():
    global db_initialized
    if not db_initialized:
        create_database()
        create_tables()
        db_initialized = True


@app.route('/')
def serve_index():
    return app.send_static_file('index.html')


@app.route('/api/log-mood', methods=['POST'])
@app.route('/api/log-mood/', methods=['POST'])
def log_mood():
    data = request.get_json() or {}
    mood_key = str(data.get('moodKey', '') or data.get('mood_key', '')).strip()
    notes = str(data.get('notes', '')).strip()

    try:
        mood_score = int(data.get('moodScore') or data.get('mood_score'))
    except (TypeError, ValueError):
        mood_score = None

    if mood_key not in MOOD_LABELS:
        return jsonify({'success': False, 'error': 'Invalid mood selection.'}), 400
    if mood_score is None or mood_score < 1 or mood_score > 10:
        return jsonify({'success': False, 'error': 'Mood score must be an integer between 1 and 10.'}), 400

    now = datetime.now(timezone.utc)
    conn = get_connection()
    try:
        cursor = conn.cursor()
        try:
            if hasattr(cursor, 'execute'):
                cursor.execute(
                    'INSERT INTO mood_logs (mood_key, mood_score, notes, created_at) VALUES (?, ?, ?, ?)' if os.getenv('DB_PROVIDER', 'mysql').lower() == 'sqlite' else 'INSERT INTO mood_logs (mood_key, mood_score, notes, created_at) VALUES (%s, %s, %s, %s)',
                    (mood_key, mood_score, notes, now)
                )
            conn.commit()
        finally:
            cursor.close()
        return jsonify({'success': True, 'message': 'Mood logged successfully.'})
    except Exception as exc:
        return jsonify({'success': False, 'error': str(exc)}), 500
    finally:
        conn.close()


@app.route('/api/insights', methods=['GET'])
@app.route('/api/insights/', methods=['GET'])
def insights():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT mood_key, mood_score, notes, created_at FROM mood_logs ORDER BY created_at DESC LIMIT 30')
            rows = cursor.fetchall()
        finally:
            cursor.close()

        if not rows:
            return jsonify({'success': True, 'insights': {
                'message': 'No mood records yet. Log your first mood today!'
            }})

        rows = [dict(row) if hasattr(row, 'keys') else {
            'mood_key': row[0],
            'mood_score': row[1],
            'notes': row[2],
            'created_at': row[3]
        } for row in rows]

        total_score = sum(row['mood_score'] for row in rows)
        count = len(rows)
        average_score = round(total_score / count, 1)
        positive_count = sum(1 for row in rows if row['mood_score'] >= 7)
        negative_count = sum(1 for row in rows if row['mood_score'] <= 4)
        trend = 'stable'
        if count >= 2 and rows[0]['mood_score'] > rows[-1]['mood_score']:
            trend = 'improving'
        elif count >= 2 and rows[0]['mood_score'] < rows[-1]['mood_score']:
            trend = 'downward'

        latest = [
            {
                'mood': MOOD_LABELS.get(row['mood_key'], row['mood_key']),
                'score': row['mood_score'],
                'notes': row['notes'],
                'createdAt': row['created_at'].isoformat() + 'Z' if hasattr(row['created_at'], 'isoformat') else str(row['created_at'])
            }
            for row in rows[:5]
        ]

        return jsonify({'success': True, 'insights': {
            'averageScore': average_score,
            'positiveCount': positive_count,
            'negativeCount': negative_count,
            'trend': trend,
            'recentEntries': latest
        }})
    except Exception as exc:
        return jsonify({'success': False, 'error': str(exc)}), 500
    finally:
        conn.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
