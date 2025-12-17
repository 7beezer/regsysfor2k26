import React, { Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import ErrorBoundary from './components/UI/ErrorBoundary';
import LoadingSpinner from './components/UI/LoadingSpinner';
import './styles/animations.css';
import Particles from './components/UI/Particles';

// Lazy load components for code splitting
const Home = React.lazy(() => import('./components/Layout/Home'));
const RegistrationWizard = React.lazy(() => import('./components/Registration/RegistrationWizard'));
const EditRegistration = React.lazy(() => import('./components/Layout/EditRegistration'));
const EditRegistrationWizard = React.lazy(() => import('./components/Registration/EditRegistrationWizard'));
const Success = React.lazy(() => import('./components/Layout/Success'));
const AdminLogin = React.lazy(() => import('./components/Admin/Login'));
const Dashboard = React.lazy(() => import('./components/Admin/Dashboard'));
const AdminEditRegistration = React.lazy(() => import('./components/Admin/EditRegistration'));
const EventParticipantsWizard = React.lazy(() => import('./components/Admin/EventParticipantsWizard'));

function AppWrapper() {
  // wrapper to access location inside Router
  const location = useLocation();
  const isAdmin = location.pathname.startsWith('/admin');

  return (
    <Suspense fallback={
          <div style={{
            minHeight: '100vh',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            backgroundColor: '#FFFFFF',
            color: '#000000'
          }}>
            <LoadingSpinner size="large" />
          </div>
        }>
          {/* particles on non-admin pages */}
          {!isAdmin && <Particles />}
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/register" element={<RegistrationWizard />} />
            <Route path="/edit" element={<EditRegistration />} />
            <Route path="/edit/:registrationId" element={<EditRegistrationWizard />} />
            <Route path="/success" element={<Success />} />
            <Route path="/admin/login" element={<AdminLogin />} />
            <Route path="/admin/dashboard" element={<Dashboard />} />
            <Route path="/admin/edit/:id" element={<AdminEditRegistration />} />
            <Route path="/admin/event-participants" element={<EventParticipantsWizard />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      );
}

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <AppWrapper />
      </Router>
    </ErrorBoundary>
  );
}

export default App;

