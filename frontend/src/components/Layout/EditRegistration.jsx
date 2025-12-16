import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../services/api';
import PixelatedInput from '../UI/PixelatedInput';
import PixelatedButton from '../UI/PixelatedButton';
import LoadingSpinner from '../UI/LoadingSpinner';
import './EditRegistration.css';

const EditRegistration = () => {
  const navigate = useNavigate();
  const [registrationId, setRegistrationId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [registration, setRegistration] = useState(null);

  const handleSearch = async () => {
    if (!registrationId.trim()) {
      setError('Please enter a registration ID');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await api.get(`/register/${registrationId.trim()}/`);
      setRegistration(response.data);
    } catch (err) {
      setError(err.message || 'Registration not found. Please check your registration ID.');
      setRegistration(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="edit-registration-container light-theme">
      <div className="edit-registration-content pixel-border-simple">
        <h1>Edit Registration</h1>
        
        {!registration ? (
          <div className="search-section">
            <PixelatedInput
              label="Enter Registration ID"
              value={registrationId}
              onChange={(e) => setRegistrationId(e.target.value)}
              placeholder="XXXX-XXXX-XXXX-XXXX"
              error={error}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            />
            <PixelatedButton onClick={handleSearch} disabled={loading}>
              {loading ? <LoadingSpinner size="small" /> : 'Search'}
            </PixelatedButton>
            <PixelatedButton variant="secondary" onClick={() => navigate('/')}>
              Back to Home
            </PixelatedButton>
          </div>
        ) : (
          <div className="edit-form">
            <p>Registration found. Click below to edit.</p>
            <div className="registration-info">
              <p><strong>School:</strong> {registration.school_name}</p>
              <p><strong>Registration ID:</strong> {registration.registration_id}</p>
            </div>
            <PixelatedButton onClick={() => navigate(`/edit/${registration.registration_id}`)}>
              Edit Registration
            </PixelatedButton>
            <PixelatedButton variant="secondary" onClick={() => {
              setRegistration(null);
              setRegistrationId('');
            }}>
              Search Another
            </PixelatedButton>
          </div>
        )}
        
        <div className="edit-footer">
          <p>Developer: Aryan Chauhan</p>
        </div>
      </div>
    </div>
  );
};

export default EditRegistration;

