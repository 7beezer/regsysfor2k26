import React from 'react';
import './LoadingSpinner.css';

const LoadingSpinner = ({ size = 'medium', className = '' }) => {
  const sizeClass = `loading-spinner-${size}`;
  
  return (
    <div className={`loading-spinner ${sizeClass} ${className}`.trim()}>
      <div className="spinner-pixel"></div>
      <div className="spinner-pixel"></div>
      <div className="spinner-pixel"></div>
      <div className="spinner-pixel"></div>
    </div>
  );
};

export default LoadingSpinner;


