import React from 'react';
import PixelatedInput from '../UI/PixelatedInput';

const SchoolInfoStep = ({ data, onChange, errors = {} }) => {
  const handleChange = (field, value) => {
    onChange({ ...data, [field]: value });
  };

  return (
    <div className="registration-step fade-in">
      <h2>School Information</h2>
      <p className="step-description">Please provide your school details</p>
      <PixelatedInput
        label="School Name"
        value={data.school_name || ''}
        onChange={(e) => handleChange('school_name', e.target.value)}
        placeholder="Enter school name"
        error={errors.school_name}
        required
      />
      <PixelatedInput
        label="Teacher In-Charge Email"
        type="email"
        value={data.school_email || ''}
        onChange={(e) => handleChange('school_email', e.target.value)}
        placeholder="school@example.com"
        error={errors.school_email}
        required
      />
      <PixelatedInput
        label="Teacher In-Charge Name"
        value={data.teacher_name || ''}
        onChange={(e) => handleChange('teacher_name', e.target.value)}
        placeholder="Enter teacher name"
        error={errors.teacher_name}
        required
      />
      <PixelatedInput
        label="Mobile Number"
        type="tel"
        value={data.teacher_mobile || ''}
        onChange={(e) => handleChange('teacher_mobile', e.target.value)}
        placeholder="+919876543210"
        error={errors.teacher_mobile}
        required
      />
    </div>
  );
};

export default SchoolInfoStep;


