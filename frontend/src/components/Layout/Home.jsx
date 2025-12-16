import React from 'react';
import { useNavigate } from 'react-router-dom';
import PixelatedButton from '../UI/PixelatedButton';
import './Home.css';

const Home = () => {
  const navigate = useNavigate();

  return (
    <div className="home-container">
      <div className="home-content pixel-border-simple">
        <div className="home-header">
          <h1>Welcome to the CODE 2K26 Registration</h1>
        </div>
        
        <div className="home-actions">
          <div className="action-card">
            <h2>Register</h2>
            <p>Start a new registration</p>
            <PixelatedButton onClick={() => navigate('/register')}>
              Register
            </PixelatedButton>
          </div>
          
          <div className="action-card">
            <h2>Edit</h2>
            <p>Already registered? Edit your registration here!</p>
            <PixelatedButton variant="secondary" onClick={() => navigate('/edit')}>
              Edit
            </PixelatedButton>
          </div>
        </div>
        
        <div className="home-footer">
          <p>Developer: Aryan Chauhan</p>
        </div>
      </div>
    </div>
  );
};

export default Home;


