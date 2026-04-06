import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';
const headers = { AdminToken: 'authenticated' };

export default function AdminDashboard() {
  const navigate = useNavigate();
  const [registrations, setRegistrations] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({ next: null, previous: null, count: 0 });
  const debounceRef = useRef(null);

  // Edit modal state
  const [editModal, setEditModal] = useState(null); // null = closed, object = registration being edited
  const [editForm, setEditForm] = useState({});
  const [editParticipants, setEditParticipants] = useState([]);
  const [editEvents, setEditEvents] = useState([]);
  const [editSaving, setEditSaving] = useState(false);
  const [editError, setEditError] = useState('');

  const fetchRegistrations = useCallback(async (query = '') => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_BASE}/admin/registrations/`, {
        params: { search: query },
        headers,
      });
      setRegistrations(res.data.results || res.data);
      setPagination({
        next: res.data.next,
        previous: res.data.previous,
        count: res.data.count || 0,
      });
    } catch (err) {
      console.error('Failed to load registrations:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchRegistrations();
  }, [fetchRegistrations]);

  const handleSearchChange = (e) => {
    const val = e.target.value;
    setSearch(val);
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => fetchRegistrations(val), 300);
  };

  const downloadPdf = async (regId) => {
    try {
      const res = await axios.get(
        `${API_BASE}/admin/registrations/${regId}/pdf/`,
        { headers, responseType: 'blob' }
      );
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.download = `registration_${regId}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      alert('Failed to download PDF.');
    }
  };

  const handleDelete = async (reg) => {
    if (!window.confirm(`Delete registration for "${reg.school_name}" (${reg.school_code})? This cannot be undone.`)) {
      return;
    }
    try {
      await axios.delete(`${API_BASE}/admin/registrations/${reg.id}/delete/`, { headers });
      fetchRegistrations(search);
    } catch (err) {
      alert('Failed to delete registration.');
    }
  };

  const openEditModal = async (reg) => {
    setEditError('');
    setEditSaving(false);
    try {
      // Fetch full registration data and events list
      const [regRes, eventsRes] = await Promise.all([
        axios.get(`${API_BASE}/admin/registrations/${reg.id}/edit/`, { headers }),
        axios.get(`${API_BASE}/events/`),
      ]);
      const data = regRes.data;
      setEditForm({
        school_name: data.school_name,
        teacher_name: data.teacher_name,
        teacher_mobile: data.teacher_mobile,
      });
      setEditParticipants(
        (data.participants || []).map((p) => ({
          event: p.event?.id ?? p.event,
          name: p.name,
          grade: p.grade,
        }))
      );
      setEditEvents(eventsRes.data);
      setEditModal(data);
    } catch (err) {
      alert('Failed to load registration details.');
    }
  };

  const handleEditSave = async () => {
    setEditError('');
    setEditSaving(true);
    try {
      const payload = {
        ...editForm,
        participants: editParticipants.map((p) => ({
          event: p.event,
          name: p.name,
          grade: parseInt(p.grade),
        })),
      };
      await axios.put(
        `${API_BASE}/admin/registrations/${editModal.id}/edit/`,
        payload,
        { headers }
      );
      setEditModal(null);
      fetchRegistrations(search);
    } catch (err) {
      const data = err.response?.data;
      setEditError(
        data
          ? typeof data === 'string'
            ? data
            : data.detail || data.non_field_errors?.[0] || JSON.stringify(data)
          : 'Failed to save.'
      );
    } finally {
      setEditSaving(false);
    }
  };

  const getEventParticipantCount = (eventId) =>
    editParticipants.filter((p) => p.event === eventId).length;

  const addEditParticipant = (event) => {
    if (getEventParticipantCount(event.id) >= event.max_participants) return;
    setEditParticipants([
      ...editParticipants,
      { event: event.id, name: '', grade: event.grade_min },
    ]);
  };

  const removeEditParticipant = (idx) => {
    setEditParticipants(editParticipants.filter((_, i) => i !== idx));
  };

  const updateEditParticipant = (idx, field, value) => {
    const updated = [...editParticipants];
    updated[idx] = { ...updated[idx], [field]: value };
    setEditParticipants(updated);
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
            <Link to="/admin/event-participants" className="btn btn-secondary" id="admin-events-link">
              Event Participants
            </Link>
            <button className="btn btn-secondary" onClick={handleLogout} id="admin-logout-btn">
              Logout
            </button>
          </div>
        </div>
      </nav>

      <div className="dashboard-content">
        <div className="school-info" style={{ marginBottom: '1.5rem' }}>
          <h1>Registrations</h1>
          {pagination.count > 0 && (
            <p>{pagination.count} total registrations</p>
          )}
        </div>

        {/* Search */}
        <div className="search-bar">
          <input
            type="text"
            className="form-input"
            placeholder="Search by school name, code, or email…"
            value={search}
            onChange={handleSearchChange}
            id="admin-search"
          />
        </div>

        {loading ? (
          <div className="flex-center" style={{ padding: '3rem' }}>
            <div className="spinner spinner-lg" />
          </div>
        ) : (
          <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
            <table className="admin-table">
              <thead>
                <tr>
                  <th>School</th>
                  <th>Code</th>
                  <th>Email</th>
                  <th>Participants</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {registrations.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                      No registrations found
                    </td>
                  </tr>
                ) : (
                  registrations.map((reg) => (
                    <tr key={reg.id}>
                      <td data-label="School" style={{ fontWeight: 500 }}>{reg.school_name}</td>
                      <td data-label="Code"><span className="badge">{reg.school_code}</span></td>
                      <td data-label="Email" style={{ color: 'var(--text-secondary)' }}>{reg.school_email}</td>
                      <td data-label="Participants">{reg.participants?.length || 0}</td>
                      <td data-label="Actions">
                        <div style={{ display: 'flex', gap: '0.25rem' }}>
                          <button className="btn btn-text" onClick={() => openEditModal(reg)}>
                            Edit
                          </button>
                          <button className="btn btn-text" onClick={() => downloadPdf(reg.id)}>
                            PDF
                          </button>
                          <button className="btn btn-text" style={{ color: 'var(--error-color)' }} onClick={() => handleDelete(reg)}>
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Edit Modal */}
      {editModal && (
        <div className="modal-overlay" onClick={() => setEditModal(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Edit Registration</h2>
              <button className="modal-close" onClick={() => setEditModal(null)}>×</button>
            </div>

            {editError && (
              <div className="error-message" style={{ marginBottom: '1rem', padding: '0.5rem 0.75rem', background: '#fef2f2', borderRadius: 'var(--radius)' }}>
                {editError}
              </div>
            )}

            <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '0.75rem' }}>
              <span className="badge">{editModal.school_code}</span>
              <span className="text-muted">{editModal.school_email}</span>
            </div>

            <div className="form-group">
              <label className="form-label">School Name</label>
              <input
                type="text"
                className="form-input"
                value={editForm.school_name || ''}
                onChange={(e) => setEditForm({ ...editForm, school_name: e.target.value })}
              />
            </div>

            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <div className="form-group" style={{ flex: 1 }}>
                <label className="form-label">Teacher Name</label>
                <input
                  type="text"
                  className="form-input"
                  value={editForm.teacher_name || ''}
                  onChange={(e) => setEditForm({ ...editForm, teacher_name: e.target.value })}
                />
              </div>
              <div className="form-group" style={{ flex: 1 }}>
                <label className="form-label">Teacher Mobile</label>
                <input
                  type="text"
                  className="form-input"
                  value={editForm.teacher_mobile || ''}
                  onChange={(e) => setEditForm({ ...editForm, teacher_mobile: e.target.value })}
                />
              </div>
            </div>

            {/* Participants */}
            <div style={{ marginBottom: '1rem' }}>
              <label className="form-label" style={{ marginBottom: '0.5rem' }}>Participants</label>
              {editParticipants.map((p, idx) => {
                const event = editEvents.find((e) => e.id === p.event);
                return (
                  <div key={idx} className="participant-row" style={{ marginBottom: '0.375rem' }}>
                    <select
                      className="form-input"
                      value={p.event}
                      onChange={(e) => updateEditParticipant(idx, 'event', parseInt(e.target.value))}
                      style={{ width: '140px', flex: 'none' }}
                    >
                      {editEvents.map((ev) => (
                        <option key={ev.id} value={ev.id}>{ev.name}</option>
                      ))}
                    </select>
                    <input
                      type="text"
                      className="form-input"
                      placeholder="Participant name"
                      value={p.name}
                      onChange={(e) => updateEditParticipant(idx, 'name', e.target.value)}
                    />
                    <input
                      type="number"
                      className="form-input grade-input"
                      min={event?.grade_min || 1}
                      max={event?.grade_max || 12}
                      value={p.grade}
                      onChange={(e) => updateEditParticipant(idx, 'grade', e.target.value)}
                    />
                    <button
                      className="remove-participant"
                      onClick={() => removeEditParticipant(idx)}
                    >×</button>
                  </div>
                );
              })}

              <select
                className="form-input"
                value=""
                onChange={(e) => {
                  const ev = editEvents.find((ev) => ev.id === parseInt(e.target.value));
                  if (ev) addEditParticipant(ev);
                }}
                style={{ marginTop: '0.375rem', maxWidth: '260px' }}
              >
                <option value="">+ Add to event…</option>
                {editEvents.map((ev) => {
                  const count = getEventParticipantCount(ev.id);
                  const isFull = count >= ev.max_participants;
                  return (
                    <option key={ev.id} value={ev.id} disabled={isFull}>
                      {ev.name} ({count}/{ev.max_participants}){isFull ? ' — Full' : ''}
                    </option>
                  );
                })}
              </select>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
              <button className="btn btn-secondary" onClick={() => setEditModal(null)}>
                Cancel
              </button>
              <button
                className="btn btn-primary"
                onClick={handleEditSave}
                disabled={editSaving}
              >
                {editSaving ? 'Saving…' : 'Save Changes'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
