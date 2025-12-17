import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login } from '../../services/auth';
import PixelatedInput from '../UI/PixelatedInput';
import PixelatedButton from '../UI/PixelatedButton';
import LoadingSpinner from '../UI/LoadingSpinner';
import './Login.css';

const AdminLogin = () => {
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const result = await login(password);
    
    if (result.success) {
      navigate('/admin/dashboard');
    } else {
      setError(result.error || 'Invalid password');
    }
    
    setLoading(false);
  };

  return (
    <div className="admin-login-container">
      <div className="admin-login-content pixel-border-simple">
        <h1>Admin Portal Login</h1>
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
          />
          <PixelatedButton type="submit" disabled={loading}>
            {loading ? <LoadingSpinner size="small" /> : 'Login'}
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


