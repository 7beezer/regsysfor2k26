import React, { useState, useEffect } from 'react';
import PixelatedInput from '../UI/PixelatedInput';
import './ParticipantStep.css';

const ParticipantStep = ({ event, participants, onChange, maxParticipants }) => {
  const [participantNames, setParticipantNames] = useState(() =>
    participants && participants.length ? participants.slice(0, maxParticipants) : Array(maxParticipants).fill('')
  );

  // Sync local state when participants prop or event changes
  useEffect(() => {
    if (participants && participants.length) {
      const list = Array(maxParticipants)
        .fill('')
        .map((_, i) => (participants[i] ? participants[i] : ''));
      setParticipantNames(list);
    } else {
      setParticipantNames(Array(maxParticipants).fill(''));
    }
  }, [participants, event?.id, maxParticipants]);

  const handleChange = (index, value) => {
    const newNames = [...participantNames];
    newNames[index] = value;
    setParticipantNames(newNames);
    onChange(newNames.filter(name => name.trim() !== ''));
  };

  return (
    <div className="participant-step fade-in">
      <h2>{event.name}</h2>
      <p className="participant-instruction">
        Enter participant names (maximum {maxParticipants}):
      </p>
      <div className="participants-list">
        {Array.from({ length: maxParticipants }).map((_, index) => (
          <PixelatedInput
            key={index}
            label={`Participant ${index + 1} Name`}
            value={participantNames[index] || ''}
            onChange={(e) => handleChange(index, e.target.value)}
            placeholder={`Enter participant ${index + 1} name`}
            required={index === 0}
          />
        ))}
      </div>
    </div>
  );
};

export default ParticipantStep;


