import React from 'react';
import './PixelatedSelect.css';

const PixelatedSelect = ({
  label,
  value,
  onChange,
  options = [],
  error = '',
  disabled = false,
  required = false,
  className = '',
  placeholder = 'Select an option',
  ...props
}) => {
  const selectId = `select-${label?.toLowerCase().replace(/\s+/g, '-') || 'select'}`;

  return (
    <div className={`pixelated-select-container ${className}`.trim()}>
      {label && (
        <label htmlFor={selectId} className="pixelated-select-label">
          {label}
          {required && <span className="required">*</span>}
        </label>
      )}
      <select
        id={selectId}
        value={value}
        onChange={onChange}
        disabled={disabled}
        required={required}
        className={`pixelated-select ${error ? 'error' : ''}`}
        {...props}
      >
        <option value="">
          {placeholder}
        </option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      {error && <div className="error-message">{error}</div>}
    </div>
  );
};

export default PixelatedSelect;
