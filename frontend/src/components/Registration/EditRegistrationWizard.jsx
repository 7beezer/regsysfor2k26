import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import api from '../../services/api';
import SchoolInfoStep from './SchoolInfoStep';
import EventSelectionStep from './EventSelectionStep';
import ParticipantStep from './ParticipantStep';
import PixelatedButton from '../UI/PixelatedButton';
import LoadingSpinner from '../UI/LoadingSpinner';
import './RegistrationWizard.css';

const EditRegistrationWizard = () => {
  const navigate = useNavigate();
  const { registrationId } = useParams();
  
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [currentStep, setCurrentStep] = useState(1);
  
  const [schoolInfo, setSchoolInfo] = useState({});
  const [selectedEvents, setSelectedEvents] = useState([]);
  const [participants, setParticipants] = useState({});
  const [allEvents, setAllEvents] = useState([]);

  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      const response = await api.get('/events/');
      const data = response.data.results || response.data;
      setAllEvents(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error('Error fetching events:', err);
    }
  };

  const fetchRegistration = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const response = await api.get(`/register/${registrationId}/`);
      const reg = response.data;
      
      // Set school info
      setSchoolInfo({
        school_name: reg.school_name,
        school_email: reg.school_email,
        teacher_name: reg.teacher_name,
        teacher_mobile: reg.teacher_mobile,
      });

      // Group participants by event
      const eventsMap = {};
      const eventIds = new Set();
      
      reg.participants.forEach(participant => {
        const eventId = participant.event;
        eventIds.add(eventId);
        
        if (!eventsMap[eventId]) {
          eventsMap[eventId] = [];
        }
        eventsMap[eventId].push(participant.name);
      });

      // Get event objects
      const events = allEvents.filter(e => eventIds.has(e.id));
      setSelectedEvents(events);
      setParticipants(eventsMap);

    } catch (err) {
      setError(err.message || 'Failed to load registration');
    } finally {
      setLoading(false);
    }
  }, [registrationId, allEvents]);

  useEffect(() => {
    if (registrationId && allEvents.length > 0) {
      fetchRegistration();
    }
  }, [fetchRegistration, registrationId, allEvents.length]);

  const handleSubmit = async () => {
    setSaving(true);
    setError('');

    try {
      // Prepare participants data
      const participantsData = [];
      selectedEvents.forEach((event) => {
        const eventParticipants = participants[event.id] || [];
        eventParticipants.forEach((name, index) => {
          participantsData.push({
            event: event.id,
            name: name.trim(),
            order: index + 1,
          });
        });
      });

      const registrationData = {
        school_name: schoolInfo.school_name.trim(),
        school_email: schoolInfo.school_email.trim(),
        teacher_name: schoolInfo.teacher_name.trim(),
        teacher_mobile: schoolInfo.teacher_mobile.trim(),
        participants: participantsData,
      };

      await api.put(`/register/${registrationId}/`, registrationData);
      navigate(`/success?registration_id=${registrationId}&updated=true`);
    } catch (err) {
      setError(err.message || 'Failed to update registration');
      setSaving(false);
    }
  };

  const totalSteps = 1 + 1 + selectedEvents.length;
  const currentEvent = currentStep > 2 ? selectedEvents[currentStep - 3] : null;

  const handleNext = () => {
    if (currentStep < totalSteps) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleParticipantChange = (eventId, names) => {
    setParticipants({ ...participants, [eventId]: names });
  };

  if (loading) {
    return (
      <div className="registration-wizard">
        <div className="wizard-container pixel-border-simple">
          <LoadingSpinner size="large" />
          <p>Loading registration...</p>
        </div>
      </div>
    );
  }

  const renderStep = () => {
    if (currentStep === 1) {
      return (
        <SchoolInfoStep
          data={schoolInfo}
          onChange={setSchoolInfo}
          errors={{}}
        />
      );
    } else if (currentStep === 2) {
      return (
        <EventSelectionStep
          selectedEvents={selectedEvents}
          onSelect={setSelectedEvents}
        />
      );
    } else if (currentStep > 2 && currentEvent) {
      return (
        <ParticipantStep
          event={currentEvent}
          participants={participants[currentEvent.id] || []}
          onChange={(names) => handleParticipantChange(currentEvent.id, names)}
          maxParticipants={currentEvent.max_participants}
        />
      );
    }
    return null;
  };

  const getStepTitle = () => {
    if (currentStep === 1) return 'School Information';
    if (currentStep === 2) return 'Select Events';
    if (currentStep > 2 && currentEvent) return `${currentEvent.name} Participants`;
    return 'Edit Registration';
  };

  return (
    <div className="registration-wizard">
      <div className="wizard-container pixel-border-simple">
        <div className="wizard-header">
          <h1>Edit Registration</h1>
          <h2>{getStepTitle()}</h2>
        </div>

        {error && (
          <div className="error-message">{error}</div>
        )}

        <div className="wizard-content">
          {renderStep()}
        </div>

        <div className="wizard-actions">
          <PixelatedButton onClick={() => navigate('/edit')}>
            Cancel
          </PixelatedButton>
          <div className="spacer" />
          {currentStep > 1 && (
            <PixelatedButton onClick={handleBack} disabled={saving}>
              Back
            </PixelatedButton>
          )}
          {currentStep < totalSteps ? (
            <PixelatedButton onClick={handleNext} disabled={saving}>
              Next →
            </PixelatedButton>
          ) : (
            <PixelatedButton onClick={handleSubmit} disabled={saving}>
              {saving ? <LoadingSpinner size="small" /> : 'Save Changes'}
            </PixelatedButton>
          )}
        </div>
      </div>
    </div>
  );
};

export default EditRegistrationWizard;


