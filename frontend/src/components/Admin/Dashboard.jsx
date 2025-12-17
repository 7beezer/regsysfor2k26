import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { isAuthenticated, logout } from '../../services/auth';
import api from '../../services/api';
import RegistrationList from './RegistrationList';
import RegistrationViewModal from './RegistrationViewModal';
import PixelatedButton from '../UI/PixelatedButton';
import SkeletonLoader from '../UI/SkeletonLoader';
import { useDebounce } from '../../hooks/useDebounce';
import './Dashboard.css';

const Dashboard = () => {
  const navigate = useNavigate();
  const [registrations, setRegistrations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [viewingRegistration, setViewingRegistration] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [refreshing, setRefreshing] = useState(false);
  
  const debouncedSearch = useDebounce(searchQuery, 500);

  useEffect(() => {
    if (!isAuthenticated()) {
      navigate('/admin/login');
      return;
    }
  }, [navigate]);

  useEffect(() => {
    fetchRegistrations();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [debouncedSearch]);

  const fetchRegistrations = async () => {
    setLoading(true);
    setError('');

    try {
      const params = debouncedSearch ? { search: debouncedSearch } : {};
      const response = await api.get('/admin/registrations/', { params });
      // Handle paginated or non-paginated response
      const data = response.data.results || response.data;
      setRegistrations(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Failed to load registrations');
      console.error('Error fetching registrations:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/admin/login');
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this registration?')) {
      return;
    }

    try {
      await api.delete(`/register/${id}/`);
      fetchRegistrations(); // Refresh list
    } catch (err) {
      alert(err.message || 'Failed to delete registration');
    }
  };

  const handleEdit = (id) => {
    navigate(`/admin/edit/${id}`);
  };

  const handleView = (registration) => {
    setViewingRegistration(registration);
  };

  const closeView = () => setViewingRegistration(null);

  const handleDownloadPDF = async (id) => {
    try {
      const response = await api.get(`/admin/registrations/${id}/pdf/`, {
        responseType: 'blob',
      });
      
      // Create blob URL and trigger download
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `registration_${id}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('PDF download error:', err);
      const errorMsg = err.response?.data?.error || err.message || 'Failed to download PDF';
      alert(errorMsg);
    }
  };

  return (
    <div className="admin-dashboard">
      <div className="dashboard-header pixel-border-simple">
        <h1>Admin Dashboard</h1>
        <div className="dashboard-actions">
          <PixelatedButton
            variant="primary"
            onClick={() => navigate('/admin/event-participants')}
          >
            EVENT SPECIFIC REGS
          </PixelatedButton>
          <PixelatedButton
            variant="secondary"
            onClick={async () => { setRefreshing(true); await fetchRegistrations(); setRefreshing(false); }}
          >
            {refreshing ? 'REFRESHING...' : 'REFRESH'}
          </PixelatedButton>
          <PixelatedButton variant="secondary" onClick={handleLogout}>
            LOGOUT
          </PixelatedButton>
        </div>
      </div>

      <div className="dashboard-content">
        <div className="search-bar">
          <input
            type="text"
            placeholder="Search by registration ID, school code, name, or email..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pixelated-input"
          />
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <SkeletonLoader count={5} />
        ) : (
          <>
            <RegistrationList
              registrations={registrations}
              onView={handleView}
              onEdit={handleEdit}
              onDelete={handleDelete}
              onDownloadPDF={handleDownloadPDF}
            />
            {viewingRegistration && (
              <RegistrationViewModal registration={viewingRegistration} onClose={closeView} />
            )}
          </>
        )}
      </div>
      <div className="branding">
        <span className="poppins-bold-oblique">code2k26</span>
      </div>
    </div>
  );
};

export default Dashboard;

