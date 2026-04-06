import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../../services/api';

export default function SignUp() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [showPassword, setShowPassword] = useState(false);
  const [form, setForm] = useState({
    school_name: '',
    teacher_name: '',
    teacher_mobile: '',
    email: '',
    password: '',
    confirm_password: '',
  });
  const [errors, setErrors] = useState({});
  const [generalError, setGeneralError] = useState('');
  const [loading, setLoading] = useState(false);
  const [isNavigating, setIsNavigating] = useState(false);

  useEffect(() => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }, []);

  const [showGuide, setShowGuide] = useState(false);

  const toggleGuide = () => setShowGuide(!showGuide);

  const handleChange = (field) => (e) => {
    setForm({ ...form, [field]: e.target.value });
    if (errors[field]) {
      setErrors({ ...errors, [field]: '' });
    }
  };

  const handleNextStep = (e) => {
    e.preventDefault();
    const newErrors = {};
    if (!form.school_name) newErrors.school_name = 'Required';
    if (!form.teacher_name) newErrors.teacher_name = 'Required';
    if (!form.teacher_mobile) newErrors.teacher_mobile = 'Required';
    if (!form.email) newErrors.email = 'Required';
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
    setStep(2);
    setErrors({});
  };

  const handlePrevStep = () => setStep(1);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setGeneralError('');
    
    if (form.password !== form.confirm_password) {
      setErrors({ confirm_password: 'Passwords do not match' });
      return;
    }

    setLoading(true);

    try {
      const submitData = { ...form };
      delete submitData.confirm_password;

      // Step 1: Sign up
      await api.post('/auth/signup/', submitData);

      // Step 2: Auto-login
      const loginRes = await api.post('/auth/login/', {
        username: submitData.email,
        password: submitData.password,
      });
      localStorage.setItem('access_token', loginRes.data.access);
      localStorage.setItem('refresh_token', loginRes.data.refresh);
      setIsNavigating(true);
      navigate('/dashboard');
    } catch (err) {
      setLoading(false);
      if (err.response && err.response.data) {
        const data = err.response.data;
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
          if (!fieldErrors.password && !fieldErrors.confirm_password) {
            setStep(1); // Go back if error is in step 1 fields
          }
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
      {/* Guide Button */}
      <button 
        onClick={toggleGuide}
        className={`guide-btn${isNavigating ? ' navigating' : ''}`}
      >
        GUIDE
      </button>

      {/* Guide Overlay */}
      {showGuide && (
        <div className="guide-overlay" onClick={toggleGuide}>
          <div className="card guide-panel" onClick={e => e.stopPropagation()}>
            <button className="guide-close" onClick={toggleGuide}>Ã—</button>
            <h2 style={{ marginBottom: '1.5rem', fontFamily: '"Space Grotesk", sans-serif' }}>How it works</h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>1. Create an Account</h3>
                <p>Register your school to get access to the Team Dashboard.</p>
              </div>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>2. Log In Anytime</h3>
                <p>Use your credentials to access the dashboard and manage your entry.</p>
              </div>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>3. Add Participants</h3>
                <p>Enter student names for any of the 17 events at CODE 2K26.</p>
              </div>
              <div>
                <h3 style={{ fontSize: '0.9375rem', marginBottom: '0.25rem' }}>4. Auto Sync</h3>
                <p>Entries sync instantly. You can edit them anytime before the deadline.</p>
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

        <form onSubmit={step === 1 ? handleNextStep : handleSubmit}>
          {step === 1 ? (
            <>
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
                  placeholder="Email"
                  value={form.email}
                  onChange={handleChange('email')}
                  required
                />
                {errors.email && <div className="error-message">{errors.email}</div>}
              </div>

              <button type="submit" className="btn btn-primary btn-full" style={{ marginTop: '0.5rem' }}>
                Continue →
              </button>
            </>
          ) : (
            <>
              <div className="form-group">
                <label className="form-label" htmlFor="signup-password">Password</label>
                <div className="password-input-wrapper">
                  <input
                    id="signup-password"
                    type={showPassword ? "text" : "password"}
                    className="form-input"
                    placeholder="Minimum 8 characters"
                    value={form.password}
                    onChange={handleChange('password')}
                    required
                    minLength="8"
                    autoFocus
                  />
                  <button type="button" className="password-toggle" onClick={() => setShowPassword(!showPassword)}>
                    {showPassword ? "Hide" : "Show"}
                  </button>
                </div>
                {errors.password && <div className="error-message">{errors.password}</div>}
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="signup-confirm-password">Confirm Password</label>
                <div className="password-input-wrapper">
                  <input
                    id="signup-confirm-password"
                    type={showPassword ? "text" : "password"}
                    className="form-input"
                    placeholder="Repeat your password"
                    value={form.confirm_password}
                    onChange={handleChange('confirm_password')}
                    required
                    minLength="8"
                  />
                </div>
                {errors.confirm_password && <div className="error-message">{errors.confirm_password}</div>}
              </div>

              <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" className="btn btn-secondary" onClick={handlePrevStep} disabled={loading}>
                  ← Back
                </button>
                <button type="submit" className="btn btn-primary" style={{ flex: 1 }} disabled={loading} id="signup-submit">
                  {loading ? 'Creating account...' : 'Register School'}
                </button>
              </div>
            </>
          )}
        </form>

        <div className="auth-footer">
          <span className="text-muted">Already registered? </span>
          <Link to="/login">Sign In</Link>
        </div>
      </div>
    </div>
  );
}
