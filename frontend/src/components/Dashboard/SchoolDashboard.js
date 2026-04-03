import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../services/api';

export default function SchoolDashboard() {
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [registration, setRegistration] = useState(null);
  const [participants, setParticipants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      const [eventsRes, regRes] = await Promise.all([
        api.get('/events/'),
        api.get('/registration/'),
      ]);
      setEvents(eventsRes.data);
      setRegistration(regRes.data);

      // Normalize participants: event can be nested object or plain int
      const normalized = (regRes.data.participants || []).map((p) => ({
        event: p.event?.id ?? p.event,
        event_name: p.event_name || '',
        name: p.name,
        grade: p.grade,
      }));
      setParticipants(normalized);
    } catch (err) {
      setError('Failed to load data. Please try again.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const getParticipantsForEvent = (eventId) =>
    participants.filter((p) => p.event === eventId);

  const addParticipant = (event) => {
    const current = getParticipantsForEvent(event.id);
    if (current.length >= event.max_participants) return;
    setParticipants([
      ...participants,
      { event: event.id, event_name: event.name, name: '', grade: event.grade_min },
    ]);
  };

  const removeParticipant = (eventId, idx) => {
    const eventParticipants = getParticipantsForEvent(eventId);
    const toRemove = eventParticipants[idx];
    const globalIdx = participants.indexOf(toRemove);
    if (globalIdx !== -1) {
      const updated = [...participants];
      updated.splice(globalIdx, 1);
      setParticipants(updated);
    }
  };

  const updateParticipant = (eventId, idx, field, value) => {
    const eventParticipants = getParticipantsForEvent(eventId);
    const target = eventParticipants[idx];
    const globalIdx = participants.indexOf(target);
    if (globalIdx !== -1) {
      const updated = [...participants];
      updated[globalIdx] = { ...updated[globalIdx], [field]: value };
      setParticipants(updated);
    }
  };

  const handleSave = async () => {
    setError('');
    setSuccessMsg('');

    // Validate
    for (const p of participants) {
      if (!p.name.trim()) {
        setError('All participant names are required.');
        return;
      }
    }

    setSaving(true);
    try {
      const payload = {
        school_name: registration.school_name,
        teacher_name: registration.teacher_name,
        teacher_mobile: registration.teacher_mobile,
        participants: participants.map((p) => ({
          event: p.event?.id ?? p.event,
          name: p.name,
          grade: parseInt(p.grade),
        })),
      };
      await api.post('/registration/', payload);
      setSuccessMsg('Changes saved successfully!');
      setTimeout(() => setSuccessMsg(''), 3000);
      // Reload to get fresh data
      await loadData();
    } catch (err) {
      if (err.response?.data) {
        const data = err.response.data;
        setError(
          typeof data === 'string'
            ? data
            : data.detail || data.non_field_errors?.[0] || JSON.stringify(data)
        );
      } else {
        setError('Failed to save. Please try again.');
      }
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete your registration? This cannot be undone.')) {
      return;
    }
    try {
      await api.delete('/registration/');
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      navigate('/');
    } catch (err) {
      setError('Failed to delete registration.');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    navigate('/login');
  };

  if (loading) {
    return (
      <div className="dashboard-page">
        <div className="min-h-screen flex-center">
          <div className="spinner spinner-lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-page">
      {/* Nav */}
      <nav className="nav">
        <div className="nav-inner">
          <div className="nav-left">
            <span className="brand">code2k26</span>
            {registration && (
              <span className="badge">{registration.school_code}</span>
            )}
          </div>
          <div className="nav-right">
            <button className="btn btn-secondary" onClick={handleLogout} id="logout-btn">
              Logout
            </button>
          </div>
        </div>
      </nav>

      {/* Content */}
      <div className="dashboard-content">
        {/* School Info */}
        {registration && (
          <div className="school-info">
            <h1>{registration.school_name}</h1>
            <div className="school-info-details">
              <span>Teacher: {registration.teacher_name}</span>
              <span>Email: {registration.school_email}</span>
              <span>Mobile: {registration.teacher_mobile}</span>
            </div>
          </div>
        )}

        {error && (
          <div className="error-message" style={{ marginBottom: '1rem', padding: '0.75rem', background: '#fef2f2', borderRadius: 'var(--radius)' }}>
            {error}
          </div>
        )}
        {successMsg && (
          <div className="success-message" style={{ marginBottom: '1rem', padding: '0.75rem', background: '#ecfdf5', borderRadius: 'var(--radius)' }}>
            {successMsg}
          </div>
        )}

        {/* Events */}
        {events.map((event, eventIdx) => {
          const eventParticipants = getParticipantsForEvent(event.id);
          return (
            <div
              className="card event-section"
              key={event.id}
              style={{ animationDelay: `${eventIdx * 0.05}s` }}
            >
              <div className="event-header">
                <h3>
                  {event.name}
                  <span className="event-grade-range">
                    Grade {event.grade_min}–{event.grade_max}
                  </span>
                </h3>
                <span className="badge">
                  {eventParticipants.length}/{event.max_participants}
                </span>
              </div>

              {eventParticipants.map((p, idx) => (
                <div className="participant-row" key={idx}>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="Participant name"
                    value={p.name}
                    onChange={(e) => updateParticipant(event.id, idx, 'name', e.target.value)}
                  />
                  <input
                    type="number"
                    className="form-input grade-input"
                    min={event.grade_min}
                    max={event.grade_max}
                    value={p.grade}
                    onChange={(e) => updateParticipant(event.id, idx, 'grade', e.target.value)}
                  />
                  <button
                    className="remove-participant"
                    onClick={() => removeParticipant(event.id, idx)}
                    title="Remove participant"
                  >
                    ×
                  </button>
                </div>
              ))}

              <button
                className="add-participant-btn"
                onClick={() => addParticipant(event)}
                disabled={eventParticipants.length >= event.max_participants}
              >
                + Add Participant
              </button>
            </div>
          );
        })}

        {/* Actions */}
        <div className="dashboard-actions">
          <button className="btn btn-danger" onClick={handleDelete} id="delete-registration-btn">
            Delete Registration
          </button>
        </div>
      </div>

      {/* Floating Save Button */}
      <button
        className="fab-save"
        onClick={handleSave}
        disabled={saving}
        id="save-changes-btn"
        title="Save Changes"
      >
        {saving ? 'Saving…' : 'Save Changes'}
      </button>
    </div>
  );
}
