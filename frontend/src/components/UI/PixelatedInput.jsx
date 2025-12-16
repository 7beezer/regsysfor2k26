import React from 'react';
import './PixelatedInput.css';

const PixelatedInput = ({
  label,
  type = 'text',
  value,
  onChange,
  placeholder = '',
  error = '',
  disabled = false,
  required = false,
  className = '',
  ...props
}) => {
  const inputId = `input-${label?.toLowerCase().replace(/\s+/g, '-') || 'input'}`;

  return (
    <div className={`pixelated-input-container ${className}`.trim()}>
      {label && (
        <label htmlFor={inputId} className="pixelated-input-label">
          {label}
          {required && <span className="required">*</span>}
        </label>
      )}
      <input
        id={inputId}
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        disabled={disabled}
        required={required}
        className={`pixelated-input ${error ? 'error' : ''}`}
        {...props}
      />
      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default PixelatedInput;


