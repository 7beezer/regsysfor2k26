import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { isAuthenticated } from '../../services/auth';
import api from '../../services/api';
import PixelatedButton from '../UI/PixelatedButton';
import SkeletonLoader from '../UI/SkeletonLoader';
import './EventParticipantsWizard.css';

const EventParticipantsWizard = () => {
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [eventParticipants, setEventParticipants] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [pdfLoading, setPdfLoading] = useState(false);
  const [authChecked, setAuthChecked] = useState(false);

  useEffect(() => {
    // Check authentication first
    if (!isAuthenticated()) {
      navigate('/admin/login');
      return;
    }
    setAuthChecked(true);
    fetchEvents();
  }, [navigate]);

  const fetchEvents = async () => {
    setLoading(true);
    setError('');

    try {
      const response = await api.get('/admin/events/');
      setEvents(response.data);
    } catch (err) {
      setError(err.message || 'Failed to load events');
      console.error('Error fetching events:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchEventParticipants = async (eventId) => {
    setLoading(true);
    setError('');

    try {
      const response = await api.get(`/admin/events/${eventId}/participants/`);
      setEventParticipants(response.data);
    } catch (err) {
      setError(err.message || 'Failed to load event participants');
      console.error('Error fetching event participants:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleEventSelect = (eventId) => {
    const event = events.find(e => e.id === parseInt(eventId));
    if (event) {
      setSelectedEvent(event);
      fetchEventParticipants(event.id);
    }
  };

  const handleDownloadPDF = async () => {
    if (!selectedEvent) return;

    setPdfLoading(true);
    try {
      const response = await api.get(`/admin/events/${selectedEvent.id}/pdf/`, {
        responseType: 'blob',
      });
      
      // Check if response contains PDF data
      if (response.data.size === 0) {
        throw new Error('Empty PDF response');
      }
      
      // Create blob URL and trigger download
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `CODE2K26_Event_${selectedEvent.code}_Participants.pdf`);
      link.style.display = 'none';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      // Show success message
      alert('PDF downloaded successfully!');
    } catch (err) {
      console.error('PDF download error:', err);
      let errorMsg = 'Failed to download PDF';
      
      if (err.response) {
        // Server responded with error status
        if (err.response.data && err.response.data.error) {
          errorMsg = err.response.data.error;
        } else if (err.response.status === 500) {
          errorMsg = 'Server error occurred while generating PDF. Please try again.';
        }
      } else if (err.request) {
        // Network error
        errorMsg = 'Network error. Please check your connection and try again.';
      }
      
      alert(errorMsg);
    } finally {
      setPdfLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('admin_authenticated');
    navigate('/admin/login');
  };

  const handleBackToAdmin = () => {
    navigate('/admin/dashboard');
  };

  // Show loading while checking authentication
  if (!authChecked) {
    return (
      <div className="event-participants-wizard">
        <div className="wizard-header">
          <h1>Event Participants Manager</h1>
        </div>
        <div className="wizard-content">
          <div className="wizard-step">
            <SkeletonLoader count={3} />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="event-participants-wizard">
      <div className="wizard-header">
        <h1>Event Participants Manager</h1>
        <div className="action-bar">
          <div></div> {/* Spacer */}
          <div className="action-buttons">
            <PixelatedButton variant="secondary" onClick={handleBackToAdmin}>
              Back to Admin Panel
            </PixelatedButton>
            <PixelatedButton variant="secondary" onClick={handleLogout}>
              Logout
            </PixelatedButton>
          </div>
        </div>
      </div>

      <div className="wizard-content">
        <div className="wizard-step">
          <h2>Select Event and View Participants</h2>
          <p>Choose an event from the dropdown to view its participants and generate PDF reports.</p>
          
          {error && <div className="error-message">{error}</div>}
          
          {loading ? (
            <SkeletonLoader count={3} />
          ) : (
            <>
              {/* Side-by-side layout for event selection */}
              <div className="event-selection-layout">
                <div className="event-dropdown-section">
                  <div className="event-dropdown">
                    <label htmlFor="event-select">Select Event:</label>
                    <select
                      id="event-select"
                      value={selectedEvent?.id || ''}
                      onChange={(e) => handleEventSelect(e.target.value)}
                    >
                      <option value="">-- Choose an event --</option>
                      {events.map((event) => (
                        <option key={event.id} value={event.id}>
                          {event.name} ({event.code}) - {event.participant_count} participants
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="event-info-section">
                  {selectedEvent ? (
                    <>
                      <h3>Selected Event Information</h3>
                      <div className="event-info-grid">
                        <div className="info-item">
                          <strong>Event Code:</strong> {selectedEvent.code}
                        </div>
                        <div className="info-item">
                          <strong>Grade Range:</strong> {selectedEvent.grade_min} - {selectedEvent.grade_max}
                        </div>
                        <div className="info-item">
                          <strong>Max Per School:</strong> {selectedEvent.max_participants}
                        </div>
                        <div className="info-item">
                          <strong>Current Participants:</strong> {selectedEvent.participant_count}
                        </div>
                      </div>
                    </>
                  ) : (
                    <p style={{ color: 'rgba(255,255,255,0.6)', fontStyle: 'italic' }}>
                      Select an event to view its information
                    </p>
                  )}
                </div>
              </div>

              {eventParticipants && (
                <div className="participants-section">
                  <div className="action-bar">
                    <h2>Participants for {selectedEvent?.name}</h2>
                    <div className="action-buttons">
                      <PixelatedButton
                        variant="secondary"
                        onClick={handleDownloadPDF}
                        disabled={pdfLoading}
                      >
                        {pdfLoading ? 'Generating PDF...' : 'Download PDF'}
                      </PixelatedButton>
                    </div>
                  </div>

                  <div className="participants-table">
                    <h3>Participant List</h3>
                    {eventParticipants.participants.length === 0 ? (
                      <p className="no-participants">No participants registered for this event yet.</p>
                    ) : (
                      <div className="table-container">
                        <table>
                          <thead>
                            <tr>
                              <th>School Name</th>
                              <th>Participant Name</th>
                              <th>Grade</th>
                              <th>Teacher In-Charge</th>
                              <th>Contact</th>
                            </tr>
                          </thead>
                          <tbody>
                            {eventParticipants.participants.map((participant) => (
                              <tr key={participant.id}>
                                <td>{participant.registration.school_name}</td>
                                <td>{participant.name}</td>
                                <td>{participant.grade}</td>
                                <td>{participant.registration.teacher_name}</td>
                                <td>{participant.registration.teacher_mobile}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
      <div className="branding">
        <span className="poppins-bold-oblique">code2k26</span>
      </div>
    </div>
  );
};

export default EventParticipantsWizard;