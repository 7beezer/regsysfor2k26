import React from 'react';

export default function LoadingSpinner({ size = 'small' }) {
  const cls = size === 'large' ? 'spinner spinner-lg' : 'spinner spinner-sm';
  return (
    <div className="flex-center" style={{ padding: '2rem' }}>
      <div className={cls} />
    </div>
  );
}
