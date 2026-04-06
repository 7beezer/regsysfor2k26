import React from 'react';
import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="hero">
      <h1 className="hero-title">code2k26</h1>
      <p className="hero-tagline">
        The inter-school technology symposium. Register your school and compete across 17 events.
      </p>
      <div className="hero-actions">
        <Link to="/signup" className="btn btn-primary" id="cta-register">
          Register Your School
        </Link>
        <Link to="/login" className="btn btn-secondary" id="cta-login">
          Login to Dashboard
        </Link>
      </div>
    </div>
  );
}
