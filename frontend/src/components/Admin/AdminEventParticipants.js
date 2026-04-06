import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';
const headers = { AdminToken: 'authenticated' };

export default function AdminEventParticipants() {
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [selectedEventId, setSelectedEventId] = useState('');
  const [participants, setParticipants] = useState([]);
  const [eventInfo, setEventInfo] = useState(null);
  const [loading, setLoading] = useState(false);
  const [eventsLoading, setEventsLoading] = useState(true);

  useEffect(() => {
    const fetchEvents = async () => {
      try {
        const res = await axios.get(`${API_BASE}/admin/events/`, { headers });
        setEvents(res.data);
      } catch (err) {
        console.error('Failed to load events:', err);
      } finally {
        setEventsLoading(false);
      }
    };
    fetchEvents();
  }, []);

  const handleEventChange = async (e) => {
    const eventId = e.target.value;
    setSelectedEventId(eventId);
    if (!eventId) {
      setParticipants([]);
      setEventInfo(null);
      return;
    }

    setLoading(true);
    try {
      const res = await axios.get(`${API_BASE}/admin/events/${eventId}/participants/`, { headers });
      setParticipants(res.data.participants || []);
      setEventInfo(res.data.event || null);
    } catch (err) {
      console.error('Failed to load participants:', err);
    } finally {
      setLoading(false);
    }
  };

  const downloadEventPdf = async () => {
    if (!selectedEventId) return;
    try {
      const res = await axios.get(
        `${API_BASE}/admin/events/${selectedEventId}/pdf/`,
        { headers, responseType: 'blob' }
      );
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.download = `event_${selectedEventId}_participants.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      alert('Failed to download PDF.');
    }
  };

  const handleLogout = () => {
    sessionStorage.removeItem('admin_token');
    navigate('/admin/login');
  };

  return (
    <div className="dashboard-page">
      {/* Nav */}
      <nav className="nav">
        <div className="nav-inner">
          <div className="nav-left">
            <span className="brand">code2k26</span>
            <span className="badge">Admin</span>
          </div>
          <div className="nav-right">
            <Link to="/admin/dashboard" className="btn btn-secondary" id="admin-back-link">
              ← Registrations
            </Link>
            <button className="btn btn-secondary" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </div>
      </nav>

      <div className="dashboard-content">
        <div className="school-info" style={{ marginBottom: '1.5rem' }}>
          <h1>Event Participants</h1>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center', marginBottom: '1.5rem' }}>
          <select
            className="form-input"
            value={selectedEventId}
            onChange={handleEventChange}
            style={{ maxWidth: '320px' }}
            id="event-select"
          >
            <option value="">Select an event…</option>
            {events.map((ev) => (
              <option key={ev.id} value={ev.id}>
                {ev.name} ({ev.participant_count} participants)
              </option>
            ))}
          </select>

          {selectedEventId && (
            <button className="btn btn-secondary" onClick={downloadEventPdf} id="download-event-pdf">
              Download Event PDF
            </button>
          )}
        </div>

        {eventsLoading ? (
          <div className="flex-center" style={{ padding: '3rem' }}>
            <div className="spinner spinner-lg" />
          </div>
        ) : loading ? (
          <div className="flex-center" style={{ padding: '3rem' }}>
            <div className="spinner spinner-lg" />
          </div>
        ) : selectedEventId && eventInfo ? (
          <div className="card" style={{ padding: 0, overflow: 'hidden', animationDelay: '0.1s' }}>
            <div style={{ padding: '1rem 1rem 0.5rem', borderBottom: '1px solid var(--border-color)' }}>
              <h3>{eventInfo.name}</h3>
              <p className="text-muted">
                Grade {eventInfo.grade_min}–{eventInfo.grade_max} · Max {eventInfo.max_participants} per school · {participants.length} total participants
              </p>
            </div>
            <table className="admin-table">
              <thead>
                <tr>
                  <th>School</th>
                  <th>Participant</th>
                  <th>Grade</th>
                </tr>
              </thead>
              <tbody>
                {participants.length === 0 ? (
                  <tr>
                    <td colSpan="3" style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                      No participants for this event
                    </td>
                  </tr>
                ) : (
                  participants.map((p) => (
                    <tr key={p.id}>
                      <td data-label="School" style={{ fontWeight: 500 }}>{p.registration?.school_name}</td>
                      <td data-label="Participant">{p.name}</td>
                      <td data-label="Grade">{p.grade}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        ) : (
          !eventsLoading && (
            <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
              Select an event to view participants
            </div>
          )
        )}
      </div>
    </div>
  );
}
