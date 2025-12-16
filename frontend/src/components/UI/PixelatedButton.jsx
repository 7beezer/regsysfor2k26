import React from 'react';
import './PixelatedButton.css';

const PixelatedButton = ({
  children,
  onClick,
  disabled = false,
  variant = 'primary',
  type = 'button',
  className = '',
  ...props
}) => {
  const classNames = `pixelated-button pixelated-button-${variant} ${className} ${
    disabled ? 'disabled' : ''
  }`.trim();

  return (
    <button
      type={type}
      className={classNames}
      onClick={onClick}
      disabled={disabled}
      {...props}
    >
      <span className="btn-inner">
        <span className="btn-text">{children}</span>
        <span className="btn-highlight" aria-hidden="true" />
      </span>
    </button>
  );
};

export default PixelatedButton;


