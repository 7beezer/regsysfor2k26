import React, { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import PixelatedButton from '../UI/PixelatedButton';
import './Success.css';

const Success = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const registrationId = searchParams.get('registration_id');
  const updated = searchParams.get('updated') === 'true';
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (registrationId) {
      try {
        await navigator.clipboard.writeText(registrationId);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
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
          setCopied(true);
          setTimeout(() => setCopied(false), 2000);
        } catch (err) {
          console.error('Failed to copy:', err);
        }
        document.body.removeChild(textArea);
      }
    }
  };

  return (
    <div className="success-container">
      <div className="success-content pixel-border-simple">
        <div className="success-icon">✓</div>
        <h1>{updated ? 'Registration Updated!' : 'Registration Successful!'}</h1>
        <p>{updated ? 'Your registration has been successfully updated' : 'Your registration has been successfully processed'}</p>
        
        {registrationId && (
          <div className="registration-id-container">
            <div className="registration-id-display">
              {registrationId}
            </div>
            <PixelatedButton
              onClick={handleCopy}
              className="copy-button"
              variant="secondary"
            >
              {copied ? 'Copied!' : 'Copy ID'}
            </PixelatedButton>
          </div>
        )}
        
        <div className="success-actions">
          <PixelatedButton onClick={() => navigate('/')}>
            Home
          </PixelatedButton>
          <PixelatedButton variant="secondary" onClick={() => navigate('/edit')}>
            Edit Registration
          </PixelatedButton>
        </div>
        

      </div>
      <div className="branding">
        <span className="poppins-bold-oblique">code2k26</span>
      </div>
    </div>
  );
};

export default Success;

