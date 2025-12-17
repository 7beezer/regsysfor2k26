import React, { useState, useEffect, useCallback, useMemo } from 'react';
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
  const [errors, setErrors] = useState({});
  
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

  const totalSteps = 1 + 1 + selectedEvents.length;

  // Progress percentage for visual bar (0-100)
  const progressPercent = useMemo(() => {
    if (totalSteps <= 1) return 0;
    return Math.round(((currentStep - 1) / (totalSteps - 1)) * 100);
  }, [currentStep, totalSteps]);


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
        // Store the full participant object with name and grade
        eventsMap[eventId].push({
          name: participant.name,
          grade: participant.grade
        });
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

  // Validate school info step
  const validateSchoolInfo = () => {
    const newErrors = {};
    if (!schoolInfo.school_name?.trim()) {
      newErrors.school_name = 'School name is required';
    }
    if (!schoolInfo.school_email?.trim()) {
      newErrors.school_email = 'Teacher in-charge email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(schoolInfo.school_email)) {
      newErrors.school_email = 'Invalid email format';
    }
    if (!schoolInfo.teacher_name?.trim()) {
      newErrors.teacher_name = 'Teacher name is required';
    }
    if (!schoolInfo.teacher_mobile?.trim()) {
      newErrors.teacher_mobile = 'Mobile number is required';
    } else if (!/^\+?[1-9]\d{9,14}$/.test(schoolInfo.teacher_mobile.replace(/\s+/g, ''))) {
      newErrors.teacher_mobile = 'Invalid mobile number format';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Analyze participant data for current step
  const analyzeParticipantErrors = (eventParticipants) => {
    const participantsWithNames = eventParticipants.filter(p => p.name?.trim());
    const participantsWithGrades = eventParticipants.filter(p => p.grade !== '' && p.grade !== null);

    // Case 1: No participant names entered at all
    if (participantsWithNames.length === 0) {
      return 'Please add at least one participant to continue';
    }

    // Case 2: Names entered but grades missing
    if (participantsWithGrades.length === 0) {
      return 'Please select grades for your participants';
    }

    // Case 3: Some participants missing grades
    const participantsMissingGrades = participantsWithNames.filter(p => !p.grade || p.grade === '');
    if (participantsMissingGrades.length > 0) {
      const names = participantsMissingGrades.map(p => p.name).join(', ');
      return `Please select grades for: ${names}`;
    }

    // Case 4: Some participants missing names (grades entered but no names)
    const participantsMissingNames = participantsWithGrades.filter(p => !p.name?.trim());
    if (participantsMissingNames.length > 0) {
      return 'Please enter names for your participants';
    }

    return null; // No errors
  };

  // Validate all participant steps
  const validateParticipants = () => {
    for (let i = 0; i < selectedEvents.length; i++) {
      const eventParticipants = participants[selectedEvents[i].id] || [];
      const errorMessage = analyzeParticipantErrors(eventParticipants);
      if (errorMessage) {
        setError(errorMessage);
        return false;
      }
    }
    return true;
  };

  const handleSubmit = async () => {
    // Validate that at least one event is selected
    if (selectedEvents.length === 0) {
      setError('Please select at least one event to continue');
      return;
    }

    if (!validateParticipants()) {
      return;
    }

    setSaving(true);
    setError('');

    try {
      // Prepare participants data - only include complete participants
      const participantsData = [];
      selectedEvents.forEach((event) => {
        const eventParticipants = participants[event.id] || [];
        eventParticipants.forEach((participant, index) => {
          // Only include participants with both name and grade
          if (participant.name?.trim() && participant.grade !== '' && participant.grade !== null) {
            participantsData.push({
              event: event.id,
              name: participant.name.trim(),
              grade: parseInt(participant.grade),
              order: index + 1,
            });
          }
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
      const errorMsg = err.response?.data?.detail || err.response?.data?.error || err.message || 'Failed to update registration';
      setError(errorMsg);
      setSaving(false);
    }
  };

  const currentEvent = currentStep > 2 ? selectedEvents[currentStep - 3] : null;

  const handleNext = () => {
    if (currentStep === 1) {
      if (!validateSchoolInfo()) {
        return;
      }
      setError('');
      setCurrentStep(2);
    } else if (currentStep === 2) {
      if (selectedEvents.length === 0) {
        setError('Please select at least one event to continue');
        return;
      }
      setError('');
      setCurrentStep(3);
    } else if (currentStep < totalSteps) {
      // Validate current participant step before moving to next
      if (currentStep >= 3) {
        const currentEventIndex = currentStep - 3;
        const currentEvent = selectedEvents[currentEventIndex];
        const eventParticipants = participants[currentEvent.id] || [];
        
        const errorMessage = analyzeParticipantErrors(eventParticipants);
        if (errorMessage) {
          setError(errorMessage);
          return;
        }
      }
      setError('');
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setError('');
      setCurrentStep(currentStep - 1);
    }
  };

  const handleParticipantChange = (eventId, participantList) => {
    // participantList is an array of objects with { name, grade }
    setParticipants({ ...participants, [eventId]: participantList });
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
          errors={errors}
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
          errors={errors}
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

        <div className="progress-bar-container" aria-hidden>
          <div className="progress-bar-bg">
            <div
              className={`progress-bar-fill ${currentStep > 1 ? 'active' : ''}`}
              style={{ width: `${progressPercent}%` }}
            />
          </div>
          <div className="progress-text">{currentStep} / {totalSteps}</div>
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


