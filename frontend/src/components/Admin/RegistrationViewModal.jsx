import React from 'react';
import PixelatedButton from '../UI/PixelatedButton';
import './RegistrationViewModal.css';

const RegistrationViewModal = ({ registration, onClose }) => {
  if (!registration) return null;

  return (
    <div className="rv-modal-backdrop">
      <div className="rv-modal frosted-card pixel-border-simple">
        <div className="rv-header">
          <h2>Registration Details</h2>
          <PixelatedButton onClick={onClose}>Close</PixelatedButton>
        </div>

        <div className="rv-body">
          <p><strong>Registration ID:</strong> {registration.registration_id}</p>
          <p><strong>School Code:</strong> {registration.school_code}</p>
          <p><strong>School Name:</strong> {registration.school_name}</p>
          <p><strong>Teacher In-Charge Email:</strong> {registration.school_email}</p>
          <p><strong>Teacher:</strong> {registration.teacher_name} — {registration.teacher_mobile}</p>

          <div className="rv-events">
            <h3>Participants</h3>
            {registration.participants && registration.participants.length ? (
              <ul>
                {registration.participants.map((p) => (
                  <li key={p.id}>{p.event_name}: {p.name} (Grade {p.grade})</li>
                ))}
              </ul>
            ) : (
              <p>No participants</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default RegistrationViewModal;
