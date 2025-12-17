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
  const [participants, setParticipants] = useState({}); // { eventId: [participants with name and grade] }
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

  // Analyze participant data for current step only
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

  // Validate participant steps
  const validateParticipants = () => {
    for (let i = 0; i < selectedEvents.length; i++) {
      const eventParticipants = participants[selectedEvents[i].id] || [];
      const errorMessage = analyzeParticipantErrors(eventParticipants);
      if (errorMessage) {
        setSubmitError(errorMessage);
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
        setSubmitError('Please select at least one event to continue');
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
        
        const errorMessage = analyzeParticipantErrors(eventParticipants);
        if (errorMessage) {
          setSubmitError(errorMessage);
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

  const handleParticipantChange = (eventId, participantList) => {
    // Store all participants including those without names to preserve grade selections
    setParticipants({ ...participants, [eventId]: participantList });
  };

  const handleSubmit = async () => {
    // Validate that at least one event is selected
    if (selectedEvents.length === 0) {
      setSubmitError('Please select at least one event to continue');
      return;
    }

    if (!validateParticipants()) {
      return;
    }

    setLoading(true);
    setSubmitError('');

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

  return (
    <div className="registration-wizard">
      <div ref={containerRef} className="wizard-container pixel-border-simple vertical">
        <div className="wizard-header">
          <h1>code2k26</h1>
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
