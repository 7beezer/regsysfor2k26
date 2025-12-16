import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import LoadingSpinner from '../UI/LoadingSpinner';
import './EventSelectionStep.css';

const EventSelectionStep = ({ selectedEvents = [], onSelect }) => {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let mounted = true;
    setLoading(true);
    api.get('/events/')
      .then((res) => {
        if (!mounted) return;
        setEvents(res.data || []);
      })
      .catch((err) => {
        if (!mounted) return;
        setError(err.message || 'Failed to load events');
      })
      .finally(() => {
        if (!mounted) return;
        setLoading(false);
      });
    return () => { mounted = false; };
  }, []);

  const toggleEvent = (ev) => {
    const exists = selectedEvents.some((s) => s.id === ev.id);
    if (exists) {
      onSelect(selectedEvents.filter((s) => s.id !== ev.id));
    } else {
      onSelect([...(selectedEvents || []), ev]);
    }
  };

  if (loading) {
    return (
      <div className="registration-step">
        <LoadingSpinner size="large" />
        <p>Loading events...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="registration-step">
        <div className="error-message">{error}</div>
      </div>
    );
  }

  return (
    <div className="event-selection-step">
      <h2>Select Events</h2>
      <p>Select the events you want to register for:</p>
      <div className="events-grid">
        {events.map((ev) => {
          const selected = (selectedEvents || []).some((s) => s.id === ev.id);
          return (
            <label key={ev.id} className={`event-radio-label ${selected ? 'selected' : ''}`}>
              <input
                type="checkbox"
                className="event-radio-input"
                checked={selected}
                onChange={() => toggleEvent(ev)}
              />
              <div className="radio-custom-box">
                <div className="radio-checkmark">{selected ? '✓' : ''}</div>
              </div>
              <div className="event-info">
                <div className="event-name">{ev.name}</div>
              </div>
            </label>
          );
        })}
      </div>
    </div>
  );
};

export default EventSelectionStep;

