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
  const [isNavigating, setIsNavigating] = useState(false);

  const [showGuide, setShowGuide] = useState(false);

  const toggleGuide = () => setShowGuide(!showGuide);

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
      setIsNavigating(true);
      navigate('/dashboard');
    } catch (err) {
      setLoading(false);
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
      <button 
        onClick={toggleGuide} 
        className="guide-button-static"
        style={{ 
          position: 'fixed', 
          top: '24px', 
          left: '24px', 
          zIndex: 100, 
          background: 'rgba(255, 255, 255, 0.85)', 
          backdropFilter: 'blur(10px)', 
          border: '1px solid var(--border-color)', 
          padding: '6px 14px', 
          borderRadius: '4px', 
          fontSize: '0.65rem', 
          fontWeight: 800, 
          letterSpacing: '0.08em', 
          cursor: 'pointer', 
          boxShadow: isNavigating ? 'none' : '0 2px 0 var(--border-strong)', 
          color: 'var(--text-primary)',
          transition: 'transform 0.35s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.1s ease, opacity 0.35s ease',
          userSelect: 'none',
          opacity: isNavigating ? 0.3 : 1,
          pointerEvents: isNavigating ? 'none' : 'auto',
          transform: isNavigating ? 'translateX(-12px)' : 'translateY(0)'
        }}
        onMouseDown={e => {
          if (isNavigating) return;
          e.currentTarget.style.transform = 'translateY(1px)';
          e.currentTarget.style.boxShadow = '0 1px 0 var(--border-strong)';
        }}
        onMouseUp={e => {
          if (isNavigating) return;
          e.currentTarget.style.transform = 'translateY(0)';
          e.currentTarget.style.boxShadow = '0 2px 0 var(--border-strong)';
        }}
        onMouseLeave={e => {
          if (isNavigating) return;
          e.currentTarget.style.transform = 'translateY(0)';
          e.currentTarget.style.boxShadow = '0 2px 0 var(--border-strong)';
        }}
      >
        GUIDE
      </button>

      {/* Translucent Guide Panel */}
      {showGuide && (
        <div 
          onClick={toggleGuide}
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: 1000,
            background: 'rgba(248, 248, 247, 0.4)',
            backdropFilter: 'blur(12px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '24px',
            animation: 'fadeIn 0.2s ease'
          }}
        >
          <div 
            onClick={e => e.stopPropagation()}
            className="card"
            style={{
              maxWidth: '480px',
              border: '1px solid var(--border-strong)',
              boxShadow: 'var(--shadow-md)',
              position: 'relative'
            }}
          >
            <button 
              onClick={toggleGuide}
              style={{
                position: 'absolute',
                top: '16px',
                right: '16px',
                background: 'none',
                border: 'none',
                fontSize: '1.2rem',
                cursor: 'pointer',
                color: 'var(--text-muted)'
              }}
            >
              Ã—
            </button>
            <h2 style={{ marginBottom: '1.5rem', fontFamily: 'Space Grotesk' }}>Quick Guide</h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>1. Create an Account</h3>
                <p>Register your school to get access to the Team Dashboard. This account is for the school's point of contact.</p>
              </div>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>2. Individual Logins</h3>
                <p>Once registered, you can log in to the dashboard any time to manage your school's entry.</p>
              </div>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>3. Log Student Participants</h3>
                <p>Use the dashboard to enter the names of students participating in any of the 17 events at CODE 2K26.</p>
              </div>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>4. Automatic Sync</h3>
                <p>Your entries are synced instantly to the main participation sheet. You can always edit them later.</p>
              </div>
            </div>
            <button 
              className="btn btn-primary btn-full" 
              style={{ marginTop: '2rem' }}
              onClick={toggleGuide}
            >
              Got it, thanks!
            </button>
          </div>
        </div>
      )}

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
            {loading ? 'Creating account...' : 'Register School'}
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
