import React from 'react';
import './PixelatedCard.css';

const PixelatedCard = ({ children, className = '', ...props }) => {
  return (
    <div className={`pixelated-card ${className}`.trim()} {...props}>
      {children}
    </div>
  );
};

export default PixelatedCard;


