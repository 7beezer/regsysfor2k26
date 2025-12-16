import React from 'react';
import './SkeletonLoader.css';

const SkeletonLoader = ({ count = 1, className = '' }) => {
  return (
    <div className={`skeleton-loader ${className}`.trim()}>
      {Array.from({ length: count }).map((_, index) => (
        <div key={index} className="skeleton-item pixel-border-simple">
          <div className="skeleton-line skeleton-title"></div>
          <div className="skeleton-line skeleton-text"></div>
          <div className="skeleton-line skeleton-text"></div>
        </div>
      ))}
    </div>
  );
};

export default SkeletonLoader;


