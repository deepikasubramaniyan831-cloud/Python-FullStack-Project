import os
import sys
import unittest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.app import app
from db import get_connection, create_database, create_tables


class MoodAppTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ['DB_PROVIDER'] = 'sqlite'
        os.environ['SQLITE_PATH'] = os.path.join(os.path.dirname(__file__), 'test_mood_logs.db')
        create_database()
        create_tables()

    @classmethod
    def tearDownClass(cls):
        sqlite_path = os.environ.get('SQLITE_PATH')
        if sqlite_path and os.path.exists(sqlite_path):
            os.remove(sqlite_path)

    def setUp(self):
        self.client = app.test_client()
        conn = get_connection()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute('DELETE FROM mood_logs')
                conn.commit()
            finally:
                try:
                    cursor.close()
                except Exception:
                    pass
        finally:
            conn.close()

    def test_log_mood_success(self):
        response = self.client.post('/api/log-mood', json={
            'moodKey': 'happy',
            'moodScore': 8,
            'notes': 'Feeling good'
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])

    def test_log_mood_invalid_score(self):
        response = self.client.post('/api/log-mood', json={
            'moodKey': 'happy',
            'moodScore': 12,
            'notes': 'Too high'
        })
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])

    def test_insights_empty(self):
        response = self.client.get('/api/insights')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('message', data['insights'])

    def test_insights_after_logs(self):
        self.client.post('/api/log-mood', json={
            'moodKey': 'sad',
            'moodScore': 3,
            'notes': 'Rough day'
        })
        self.client.post('/api/log-mood', json={
            'moodKey': 'happy',
            'moodScore': 9,
            'notes': 'Better now'
        })

        response = self.client.get('/api/insights')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['insights']['positiveCount'], 1)
        self.assertEqual(data['insights']['negativeCount'], 1)
        self.assertEqual(data['insights']['averageScore'], 6.0)


if __name__ == '__main__':
    unittest.main()
