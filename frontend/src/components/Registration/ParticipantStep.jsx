import React, { useState, useEffect } from 'react';
import PixelatedInput from '../UI/PixelatedInput';
import PixelatedSelect from '../UI/PixelatedSelect';
import './ParticipantStep.css';

const ParticipantStep = ({ event, participants, onChange, maxParticipants, errors = {} }) => {
  const [participantData, setParticipantData] = useState(() =>
    participants && participants.length
      ? participants.slice(0, maxParticipants).map(p => ({
          name: p.name || '',
          grade: p.grade || ''
        }))
      : Array(maxParticipants).fill().map(() => ({ name: '', grade: '' }))
  );

  // Sync local state when participants prop or event changes
  useEffect(() => {
    if (participants && Array.isArray(participants) && participants.length > 0) {
      // Create array with all slots filled
      const list = Array(maxParticipants).fill(null).map((_, i) => {
        if (i < participants.length && participants[i]) {
          const p = participants[i];
          // Handle both string (legacy) and object formats
          if (typeof p === 'string') {
            return { name: p, grade: '' };
          }
          return {
            name: p.name || '',
            grade: p.grade || ''
          };
        }
        return { name: '', grade: '' };
      });
      setParticipantData(list);
    } else {
      // Reset to empty if no participants
      setParticipantData(Array(maxParticipants).fill(null).map(() => ({ name: '', grade: '' })));
    }
  }, [participants, event?.id, maxParticipants]);

  // Generate grade options based on event's grade range
  const generateGradeOptions = () => {
    const options = [];
    const minGrade = event.grade_min || 1;
    const maxGrade = event.grade_max || 12;
    for (let i = minGrade; i <= maxGrade; i++) {
      options.push({ value: i, label: `Grade ${i}` });
    }
    return options;
  };

  const gradeOptions = generateGradeOptions();

  const handleNameChange = (index, value) => {
    const newData = [...participantData];
    newData[index] = { ...newData[index], name: value };
    setParticipantData(newData);
    
    // Pass back all participants (including those without names) to preserve grade selections
    onChange(newData);
  };

  const handleGradeChange = (index, value) => {
    const newData = [...participantData];
    // Convert to number but keep empty string if value is empty
    const gradeValue = value ? parseInt(value) : '';
    newData[index] = { ...newData[index], grade: gradeValue };
    setParticipantData(newData);
    
    // Pass back all participants (including those without names) to preserve grade selections
    onChange(newData);
  };

  return (
    <div className="participant-step fade-in">
      <h2>{event.name}</h2>
      <p className="participant-instruction">
        Enter participant names and select grades (maximum {maxParticipants}):
      </p>
      <p className="grade-range-info">
        Grade Range: {event.grade_min || 1} - {event.grade_max || 12}
      </p>
      
      {errors.participants && (
        <div className="error-message participants-error">{errors.participants}</div>
      )}
      
      <div className="participants-list">
        {Array.from({ length: maxParticipants }).map((_, index) => (
          <div key={index} className="participant-row">
            <PixelatedInput
              label={`Participant ${index + 1} Name`}
              value={participantData[index]?.name || ''}
              onChange={(e) => handleNameChange(index, e.target.value)}
              placeholder={`Enter participant ${index + 1} name`}
              error={errors[`participant_${index}_name`]}
              required={index === 0}
              className="participant-name-input"
            />
            <PixelatedSelect
              label={`Participant ${index + 1} Grade`}
              value={participantData[index]?.grade ? String(participantData[index].grade) : ''}
              onChange={(e) => handleGradeChange(index, e.target.value)}
              options={gradeOptions}
              error={errors[`participant_${index}_grade`]}
              required={index === 0}
              placeholder="Select grade"
              className="participant-grade-select"
            />
          </div>
        ))}
      </div>
    </div>
  );
};

export default ParticipantStep;
