import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../../services/api';

export default function SignUp() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    school_name: '',
    teacher_name: '',
    teacher_mobile: '',
    email: '',
    password: '',
  });
  const [errors, setErrors] = useState({});
  const [generalError, setGeneralError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (field) => (e) => {
    setForm({ ...form, [field]: e.target.value });
    if (errors[field]) {
      setErrors({ ...errors, [field]: '' });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setGeneralError('');
    setLoading(true);

    try {
      // Step 1: Sign up
      await api.post('/auth/signup/', form);

      // Step 2: Auto-login
      const loginRes = await api.post('/auth/login/', {
        username: form.email,
        password: form.password,
      });
      localStorage.setItem('access_token', loginRes.data.access);
      localStorage.setItem('refresh_token', loginRes.data.refresh);
      navigate('/dashboard');
    } catch (err) {
      if (err.response && err.response.data) {
        const data = err.response.data;
        // DRF returns field-level errors as {field: [errors]}
        const fieldErrors = {};
        let hasFieldErrors = false;
        for (const [key, value] of Object.entries(data)) {
          if (Array.isArray(value)) {
            fieldErrors[key] = value.join(' ');
            hasFieldErrors = true;
          }
        }
        if (hasFieldErrors) {
          setErrors(fieldErrors);
        } else {
          setGeneralError(data.detail || data.error || 'Registration failed. Please try again.');
        }
      } else {
        setGeneralError('Network error. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="card card-auth">
        <div className="auth-header">
          <div className="auth-brand">code2k26</div>
          <p className="auth-subtitle">Register your school for the symposium</p>
        </div>

        {generalError && (
          <div className="error-message" style={{ textAlign: 'center', marginBottom: '1rem' }}>
            {generalError}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label" htmlFor="signup-school">School Name</label>
            <input
              id="signup-school"
              type="text"
              className="form-input"
              placeholder="Enter your school name"
              value={form.school_name}
              onChange={handleChange('school_name')}
              required
              autoFocus
            />
            {errors.school_name && <div className="error-message">{errors.school_name}</div>}
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="signup-teacher">Teacher Name</label>
            <input
              id="signup-teacher"
              type="text"
              className="form-input"
              placeholder="Full name of Teacher In-Charge"
              value={form.teacher_name}
              onChange={handleChange('teacher_name')}
              required
            />
            {errors.teacher_name && <div className="error-message">{errors.teacher_name}</div>}
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="signup-mobile">Teacher Mobile</label>
            <input
              id="signup-mobile"
              type="text"
              className="form-input"
              placeholder="+919999999999"
              value={form.teacher_mobile}
              onChange={handleChange('teacher_mobile')}
              required
            />
            {errors.teacher_mobile && <div className="error-message">{errors.teacher_mobile}</div>}
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="signup-email">Email</label>
            <input
              id="signup-email"
              type="email"
              className="form-input"
              placeholder="teacher@school.edu"
              value={form.email}
              onChange={handleChange('email')}
              required
            />
            {errors.email && <div className="error-message">{errors.email}</div>}
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="signup-password">Password</label>
            <input
              id="signup-password"
              type="password"
              className="form-input"
              placeholder="Minimum 8 characters"
              value={form.password}
              onChange={handleChange('password')}
              required
              minLength="8"
            />
            {errors.password && <div className="error-message">{errors.password}</div>}
          </div>

          <button
            type="submit"
            className="btn btn-primary btn-full"
            disabled={loading}
            id="signup-submit"
          >
            {loading ? 'Creating account…' : 'Register School'}
          </button>
        </form>

        <div className="auth-footer">
          <span className="text-muted">Already registered? </span>
          <Link to="/login">Sign In</Link>
        </div>
      </div>
    </div>
  );
}
