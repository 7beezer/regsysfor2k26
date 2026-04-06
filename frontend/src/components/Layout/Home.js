import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

export default function Home() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      setIsLoggedIn(true);
    }
  }, []);

  return (
    <div className="hero">
      <h1 className="hero-title">code2k26</h1>
      <p className="hero-tagline">
        The inter-school technology symposium. Register your school and compete across 17 events.
      </p>
      <div className="hero-actions">
        {isLoggedIn ? (
          <Link to="/dashboard" className="btn btn-primary" id="cta-dashboard">
            Go to Dashboard
          </Link>
        ) : (
          <>
            <Link to="/signup" className="btn btn-primary" id="cta-register">
              Register Your School
            </Link>
            <Link to="/login" className="btn btn-secondary" id="cta-login">
              Login to Dashboard
            </Link>
          </>
        )}
      </div>
    </div>
  );
}
