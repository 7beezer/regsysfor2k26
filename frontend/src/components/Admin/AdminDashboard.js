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

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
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
                      <td style={{ fontWeight: 500 }}>{reg.school_name}</td>
                      <td><span className="badge">{reg.school_code}</span></td>
                      <td style={{ color: 'var(--text-secondary)' }}>{reg.school_email}</td>
                      <td>{reg.participants?.length || 0}</td>
                      <td>
                        <button
                          className="btn btn-text"
                          onClick={() => downloadPdf(reg.id)}
                        >
                          Download PDF
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
