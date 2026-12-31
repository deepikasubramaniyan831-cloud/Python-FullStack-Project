import { useEffect, useState } from 'react';

const moods = [
  { key: 'very_happy', emoji: '😄', label: 'Very Happy' },
  { key: 'happy', emoji: '🙂', label: 'Happy' },
  { key: 'neutral', emoji: '😐', label: 'Neutral' },
  { key: 'sad', emoji: '😔', label: 'Sad' },
  { key: 'very_sad', emoji: '😭', label: 'Very Sad' }
];

function MoodOption({ mood, selected, onSelect }) {
  return (
    <button
      type="button"
      className={`mood-button ${selected ? 'active' : ''}`}
      onClick={() => onSelect(mood.key)}
      aria-pressed={selected}
    >
      <span>{mood.emoji}</span>
      <small>{mood.label}</small>
    </button>
  );
}

function InsightCard({ label, value }) {
  return (
    <div className="insight-card">
      <strong>{value}</strong>
      <span>{label}</span>
    </div>
  );
}

export default function App() {
  const [moodKey, setMoodKey] = useState('neutral');
  const [moodScore, setMoodScore] = useState(5);
  const [notes, setNotes] = useState('');
  const [message, setMessage] = useState('Share how you feel today.');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [insights, setInsights] = useState(null);
  const [error, setError] = useState(null);
  const [suggestions, setSuggestions] = useState([]);

  const suggestionItems = [
    {
      title: 'Listen to calming music',
      description: 'Play a relaxing tune on YouTube to help settle your mind.',
      url: 'https://www.youtube.com/watch?v=2OEL4P1Rz04',
      linkText: 'Listen on YouTube'
    },
    {
      title: 'Try gentle stretching',
      description: 'Move slowly through a few simple stretches to ease tension.',
      url: 'https://www.youtube.com/watch?v=sTANio_2E0Q',
      linkText: 'Stretch with YouTube'
    },
    
  ];

  useEffect(() => {
    fetch('/api/insights/')
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          setInsights(data.insights);
        }
      })
      .catch(() => {
        setError('Could not load insights.');
      });
  }, []);

  const handleMoodSubmit = async (event) => {
    event.preventDefault();
    setIsSubmitting(true);
    setMessage('Saving your mood...');
    setError(null);

    const payload = { mood_key: moodKey, mood_score: moodScore, notes };
    const response = await fetch('/api/log-mood/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await response.json();

    if (data.success) {
      setMessage('Mood logged successfully!');
      setNotes('');
      setMoodScore(5);
      setMoodKey('neutral');
      setSuggestions(suggestionItems);
      loadInsights();
    } else {
      setError(data.error || 'Unable to save mood.');
      setMessage('');
      setSuggestions([]);
    }
    setIsSubmitting(false);
  };

  const loadInsights = () => {
    fetch('/api/insights/')
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          setInsights(data.insights);
        }
      })
      .catch(() => {
        setError('Could not refresh insights.');
      });
  };

  return (
    <div className="app-shell">
      <header className="page-header">
        <h1>Log Your Mood</h1>
        <p>Record your daily emotions with emoji, score, and notes. The app gives you quick insights from your recent mood entries.</p>
      </header>

      <section className="card">
        <form onSubmit={handleMoodSubmit}>
          <div>
            <label htmlFor="mood-range">Mood Score: <strong>{moodScore}</strong></label>
            <div className="slider-row">
              <div className="range-control">
                <input
                  id="mood-range"
                  type="range"
                  min="1"
                  max="10"
                  value={moodScore}
                  onChange={(e) => setMoodScore(Number(e.target.value))}
                />
              </div>
            </div>
          </div>

          <div className="mood-grid" role="group" aria-label="Mood options">
            {moods.map((mood) => (
              <MoodOption key={mood.key} mood={mood} selected={mood.key === moodKey} onSelect={setMoodKey} />
            ))}
          </div>

          <div className="notes-group">
            <label htmlFor="notes">Optional Notes</label>
            <textarea
              id="notes"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Write about your day, what affected your mood, or anything you'd like to remember."
              maxLength={500}
            />
          </div>

          <div className="form-footer">
            <div className="form-message">
              {error ? <span style={{ color: '#ef4444' }}>{error}</span> : message}
            </div>
            <button className="primary" type="submit" disabled={isSubmitting}>
              {isSubmitting ? 'Logging...' : 'Log Mood'}
            </button>
          </div>
        </form>
      </section>

      {suggestions.length > 0 && (
        <section className="suggestions">
          <h2>Suggestions for you</h2>
          <p>Here are a few gentle ideas to support your mood after logging it.</p>
          <div className="suggestions-grid">
            {suggestions.map((item, index) => (
              <article key={index} className="suggestion-card">
                <h3>{item.title}</h3>
                <p>{item.description}</p>
                {item.url ? (
                  <a href={item.url} target="_blank" rel="noreferrer">{item.linkText || 'Open YouTube'}</a>
                ) : (
                  <span>Reach out to someone you trust.</span>
                )}
              </article>
            ))}
          </div>
        </section>
      )}

      {insights && (
        <section className="insights">
          <h2>Mental Health Insights</h2>
          {insights.message ? (
            <p>{insights.message}</p>
          ) : (
            <>
              <div className="insights-grid">
                <InsightCard label="Average mood score" value={insights.averageScore} />
                <InsightCard label="Positive check-ins" value={`${insights.positiveCount}`} />
                <InsightCard label="Low mood check-ins" value={`${insights.negativeCount}`} />
              </div>
              <div className="recent-list">
                {insights.recentEntries.map((entry, index) => (
                  <article key={index} className="recent-item">
                    <time>{new Date(entry.createdAt).toLocaleString()}</time>
                    <strong>{entry.mood} · {entry.score}/10</strong>
                    {entry.notes && <p>{entry.notes}</p>}
                  </article>
                ))}
              </div>
            </>
          )}
        </section>
      )}
    </div>
  );
}
