import React, { useState } from 'react';
import PixelatedCard from '../UI/PixelatedCard';
import PixelatedButton from '../UI/PixelatedButton';
import './RegistrationList.css';

const RegistrationList = ({ registrations, onView, onEdit, onDelete, onDownloadPDF }) => {
  const [copiedId, setCopiedId] = useState(null);

  const handleCopyId = async (registrationId) => {
    try {
      await navigator.clipboard.writeText(registrationId);
      setCopiedId(registrationId);
      setTimeout(() => setCopiedId(null), 2000);
    } catch (err) {
      // Fallback for older browsers
      const textArea = document.createElement('textarea');
      textArea.value = registrationId;
      textArea.style.position = 'fixed';
      textArea.style.opacity = '0';
      document.body.appendChild(textArea);
      textArea.select();
      try {
        document.execCommand('copy');
        setCopiedId(registrationId);
        setTimeout(() => setCopiedId(null), 2000);
      } catch (err) {
        console.error('Failed to copy:', err);
      }
      document.body.removeChild(textArea);
    }
  };
  if (registrations.length === 0) {
    return (
      <div className="no-registrations">
        <p>No registrations found.</p>
      </div>
    );
  }

  return (
    <div className="registration-list">
      {registrations.map((registration) => (
        <PixelatedCard key={registration.id} className="registration-card">
          <div className="registration-header">
            <div className="registration-id-section">
              <h3>{registration.school_code}</h3>
              <span className="event-count">{registration.event_count || 0} Event(s)</span>
            </div>
            <div className="registration-actions">
              <PixelatedButton
                variant="secondary"
                onClick={() => onView && onView(registration)}
              >
                View
              </PixelatedButton>
              <PixelatedButton
                variant="secondary"
                onClick={() => onEdit(registration.id)}
              >
                Edit
              </PixelatedButton>
              <PixelatedButton
                variant="secondary"
                onClick={() => onDownloadPDF(registration.id)}
              >
                PDF
              </PixelatedButton>
              <PixelatedButton
                variant="secondary"
                onClick={() => onDelete(registration.id)}
              >
                Delete
              </PixelatedButton>
            </div>
          </div>
          
          <div className="registration-details">
            <div className="registration-id-row">
              <p className="registration-id">{registration.registration_id}</p>
              <button
                className="copy-id-button"
                onClick={() => handleCopyId(registration.registration_id)}
                title="Copy Registration ID"
              >
                {copiedId === registration.registration_id ? '✓ Copied' : 'Copy'}
              </button>
            </div>
            <p className="school-name">{registration.school_name}</p>
            <p className="contact-info">
              {registration.teacher_name}, {registration.teacher_mobile}
            </p>
          </div>
        </PixelatedCard>
      ))}
    </div>
  );
};

export default RegistrationList;

