import React, { useState, useMemo, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../services/api';
import SchoolInfoStep from './SchoolInfoStep';
import EventSelectionStep from './EventSelectionStep';
import ParticipantStep from './ParticipantStep';
import PixelatedButton from '../UI/PixelatedButton';
import LoadingSpinner from '../UI/LoadingSpinner';
import './RegistrationWizard.css';

const RegistrationWizard = () => {
  const navigate = useNavigate();
  
  const [currentStep, setCurrentStep] = useState(1);
  const [schoolInfo, setSchoolInfo] = useState({});
  const [selectedEvents, setSelectedEvents] = useState([]);
  const [participants, setParticipants] = useState({}); // { eventId: [names] }
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [submitError, setSubmitError] = useState('');

  // Calculate total steps: 1 (school info) + 1 (event selection) + N (participant steps)
  const totalSteps = 1 + 1 + selectedEvents.length;

  const containerRef = useRef(null);

  // Progress percentage for visual bar (0-100)
  const progressPercent = useMemo(() => {
    if (totalSteps <= 1) return 0;
    return Math.round(((currentStep - 1) / (totalSteps - 1)) * 100);
  }, [currentStep, totalSteps]);

  const [progressExpanded, setProgressExpanded] = useState(false);

  // Expand compressed progress display when user proceeds past event selection
  useEffect(() => {
    if (selectedEvents.length > 0 && currentStep > 2) {
      setProgressExpanded(true);
    } else if (selectedEvents.length === 0) {
      setProgressExpanded(false);
    }
  }, [selectedEvents.length, currentStep]);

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

  // Validate participant steps
  const validateParticipants = () => {
    for (const event of selectedEvents) {
      const eventParticipants = participants[event.id] || [];
      if (eventParticipants.length === 0) {
        setSubmitError('Please enter at least 1 participant');
        return false;
      }
    }
    return true;
  };

  const handleNext = () => {
    if (currentStep === 1) {
      if (!validateSchoolInfo()) {
        return;
      }
      setSubmitError('');
      setCurrentStep(2);
    } else if (currentStep === 2) {
      if (selectedEvents.length === 0) {
        setSubmitError('Please select at least one event to continue.');
        return;
      }
      setSubmitError('');
      setCurrentStep(3);
    } else if (currentStep < totalSteps) {
      // Validate current participant step before moving to next
      if (currentStep >= 3) {
        const currentEventIndex = currentStep - 3;
        const currentEvent = selectedEvents[currentEventIndex];
        const eventParticipants = participants[currentEvent.id] || [];
        if (eventParticipants.length === 0) {
          setSubmitError('Please enter at least 1 participant');
          return;
        }
      }
      setSubmitError('');
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setSubmitError('');
      setCurrentStep(currentStep - 1);
    }
  };

  const handleParticipantChange = (eventId, names) => {
    setParticipants({ ...participants, [eventId]: names });
  };

  const handleSubmit = async () => {
    // Validate that at least one event is selected
    if (selectedEvents.length === 0) {
      setSubmitError('Please select at least one event to continue.');
      return;
    }

    if (!validateParticipants()) {
      return;
    }

    setLoading(true);
    setSubmitError('');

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

      const response = await api.post('/register/', registrationData);
      
      // Navigate to success page with registration ID
      navigate(`/success?registration_id=${response.data.registration_id}`);
    } catch (error) {
      const errorMsg = error.response?.data?.detail || error.response?.data?.error || error.message || 'Registration failed. Please try again.';
      setSubmitError(errorMsg);
      setLoading(false);
    }
  };

  // Get current event for participant step
  const currentEvent = useMemo(() => {
    if (currentStep > 2) {
      const eventIndex = currentStep - 3;
      return selectedEvents[eventIndex];
    }
    return null;
  }, [currentStep, selectedEvents]);

  // Center the container whenever relevant form data changes (smooth UX when fields filled)
  useEffect(() => {
    if (!containerRef.current) return;
    // scroll container into center of viewport
    try {
      containerRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } catch (e) {
      // ignore in environments that don't support
    }
  }, [schoolInfo, selectedEvents, participants, currentStep]);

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
        />
      );
    }
    return null;
  };

  const getStepTitle = () => {
    if (currentStep === 1) return 'School Information';
    if (currentStep === 2) return 'Select Events';
    if (currentStep > 2 && currentEvent) return `${currentEvent.name.toUpperCase()} CODE2K26`;
    return 'Registration';
  };

  return (
    <div className="registration-wizard">
      <div ref={containerRef} className="wizard-container pixel-border-simple vertical">
        <div className="wizard-header">
          <h1>code2k26</h1>
        </div>

        <div className="progress-bar-container" aria-hidden>
          <div className="progress-bar-bg">
            <div className="progress-bar-fill" style={{ width: `${progressPercent}%` }} />
          </div>
          <div className="progress-text">{currentStep} / {totalSteps}</div>
        </div>

        <div className="wizard-content">
          {renderStep()}
        </div>

        {submitError && (
          <div className="error-message">{submitError}</div>
        )}

        <div className="wizard-actions">
          {currentStep === 1 && (
            <PixelatedButton variant="secondary" onClick={() => navigate('/')}>
              Back
            </PixelatedButton>
          )}
          {currentStep > 1 && (
            <PixelatedButton onClick={handleBack} disabled={loading}>
              Back
            </PixelatedButton>
          )}
          <div className="spacer" />
          {currentStep < totalSteps ? (
            <PixelatedButton onClick={handleNext} disabled={loading}>
              Next
            </PixelatedButton>
          ) : (
            <PixelatedButton onClick={handleSubmit} disabled={loading}>
              {loading ? <LoadingSpinner size="small" /> : 'Submit'}
            </PixelatedButton>
          )}
        </div>
      </div>
    </div>
  );
};

export default RegistrationWizard;


