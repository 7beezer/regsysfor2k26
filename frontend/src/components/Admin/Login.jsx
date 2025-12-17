import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../services/api';
import PixelatedInput from '../UI/PixelatedInput';
import PixelatedButton from '../UI/PixelatedButton';
import LoadingSpinner from '../UI/LoadingSpinner';
import './Login.css';

const AdminLogin = () => {
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [cooldownTime, setCooldownTime] = useState(0);
  const [failedAttempts, setFailedAttempts] = useState(0);

  // Load failed attempts and cooldown from localStorage
  useEffect(() => {
    const savedFailedAttempts = parseInt(localStorage.getItem('admin_failed_attempts') || '0');
    const savedCooldownTime = parseInt(localStorage.getItem('admin_cooldown_time') || '0');
    const now = Date.now();
    
    if (savedCooldownTime > now) {
      setCooldownTime(Math.ceil((savedCooldownTime - now) / 1000));
      setFailedAttempts(savedFailedAttempts);
    } else {
      // Cooldown expired, reset
      localStorage.removeItem('admin_failed_attempts');
      localStorage.removeItem('admin_cooldown_time');
    }
  }, []);

  // Cooldown timer
  useEffect(() => {
    if (cooldownTime > 0) {
      const timer = setInterval(() => {
        setCooldownTime(prev => {
          const newTime = prev - 1;
          if (newTime <= 0) {
            // Cooldown ended, reset failed attempts
            localStorage.removeItem('admin_failed_attempts');
            localStorage.removeItem('admin_cooldown_time');
            setFailedAttempts(0);
            return 0;
          }
          return newTime;
        });
      }, 1000);

      return () => clearInterval(timer);
    }
  }, [cooldownTime]);

  const getCooldownDuration = (attempts) => {
    // Allow 3 attempts without cooldown, then progressive: 15s, 30s, 60s, 120s, 300s
    const cooldowns = [0, 0, 0, 15, 30, 60, 120, 300]; // 0,1,2 attempts = no cooldown
    return cooldowns[Math.min(attempts, cooldowns.length - 1)];
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Check if in cooldown
    if (cooldownTime > 0) {
      setError(`Too many failed attempts. Please wait ${cooldownTime} seconds before trying again.`);
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await api.post('/admin/login/', { password });
      
      if (response.data.success) {
        // Reset failed attempts on successful login
        localStorage.removeItem('admin_failed_attempts');
        localStorage.removeItem('admin_cooldown_time');
        setFailedAttempts(0);
        localStorage.setItem('admin_token', 'authenticated');
        localStorage.setItem('admin_authenticated', 'true');
        navigate('/admin/dashboard');
      } else {
        // Handle failed login
        handleFailedLogin();
      }
    } catch (error) {
      // Check if this is a 401 from login attempt (not a redirect-worthy error)
      if (error.response && error.response.status === 401) {
        handleFailedLogin();
      } else {
        // Other errors (network, server, etc.)
        setError(error.message || 'Login failed. Please try again.');
      }
    }
    
    setLoading(false);
  };

  const handleFailedLogin = () => {
    const newFailedAttempts = failedAttempts + 1;
    setFailedAttempts(newFailedAttempts);
    
    // Calculate cooldown
    const cooldownDuration = getCooldownDuration(newFailedAttempts);
    const cooldownEndTime = Date.now() + (cooldownDuration * 1000);
    
    if (cooldownDuration > 0) {
      setCooldownTime(cooldownDuration);
      localStorage.setItem('admin_failed_attempts', newFailedAttempts.toString());
      localStorage.setItem('admin_cooldown_time', cooldownEndTime.toString());
      setError(`Invalid password. Too many failed attempts. Please wait ${cooldownDuration} seconds before trying again.`);
    } else {
      setError('Invalid password');
    }
  };

  const isDisabled = cooldownTime > 0 || loading;

  return (
    <div className="admin-login-container">
      <div className="admin-login-content pixel-border-simple">
        <h1>Admin Portal Login</h1>
        
        {cooldownTime > 0 && (
          <div className="cooldown-warning pixel-border-simple">
            <p>🔒 Security Lock Active</p>
            <p>Too many failed login attempts.</p>
            <p>Please wait <strong>{cooldownTime}</strong> seconds before trying again.</p>
          </div>
        )}
        
        {failedAttempts > 0 && cooldownTime === 0 && (
          <div className="attempts-warning">
            <p>⚠️ Failed attempts: {failedAttempts}</p>
            {failedAttempts < 3 ? (
              <p>Next cooldown: {getCooldownDuration(failedAttempts + 1)}s (after {3 - failedAttempts} more attempt{failedAttempts === 2 ? '' : 's'})</p>
            ) : (
              <p>Next cooldown: {getCooldownDuration(failedAttempts + 1)}s</p>
            )}
          </div>
        )}
        
        <form onSubmit={handleSubmit}>
          <PixelatedInput
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter admin password"
            error={error}
            required
            autoFocus
            disabled={isDisabled}
          />
          <PixelatedButton type="submit" disabled={isDisabled}>
            {loading ? <LoadingSpinner size="small" /> :
             cooldownTime > 0 ? `Wait ${cooldownTime}s` : 'Login'}
          </PixelatedButton>
        </form>
      </div>
      <div className="branding">
        <span className="poppins-bold-oblique">code2k26</span>
      </div>
    </div>
  );
};

export default AdminLogin;


