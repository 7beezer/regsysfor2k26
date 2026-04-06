import React, { Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import ErrorBoundary from './components/UI/ErrorBoundary';
import LoadingSpinner from './components/UI/LoadingSpinner';

// Lazy load all page components
const Home = React.lazy(() => import('./components/Layout/Home'));
const Login = React.lazy(() => import('./components/Auth/Login'));
const SignUp = React.lazy(() => import('./components/Auth/SignUp'));
const ForgotPassword = React.lazy(() => import('./components/Auth/ForgotPassword'));
const ResetPassword = React.lazy(() => import('./components/Auth/ResetPassword'));
const SchoolDashboard = React.lazy(() => import('./components/Dashboard/SchoolDashboard'));
const AdminLogin = React.lazy(() => import('./components/Admin/AdminLogin'));
const AdminDashboard = React.lazy(() => import('./components/Admin/AdminDashboard'));
const AdminEventParticipants = React.lazy(() => import('./components/Admin/AdminEventParticipants'));

function ProtectedRoute({ children }) {
  const token = localStorage.getItem('access_token');
  if (!token) return <Navigate to="/login" replace />;
  return children;
}

function AdminProtectedRoute({ children }) {
  const adminToken = sessionStorage.getItem('admin_token');
  if (adminToken !== 'authenticated') return <Navigate to="/admin/login" replace />;
  return children;
}

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <Suspense
          fallback={
            <div className="min-h-screen flex-center">
              <LoadingSpinner size="large" />
            </div>
          }
        >
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<SignUp />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/reset-password/:uid/:token" element={<ResetPassword />} />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <SchoolDashboard />
                </ProtectedRoute>
              }
            />
            <Route path="/admin/login" element={<AdminLogin />} />
            <Route
              path="/admin/dashboard"
              element={
                <AdminProtectedRoute>
                  <AdminDashboard />
                </AdminProtectedRoute>
              }
            />
            <Route
              path="/admin/event-participants"
              element={
                <AdminProtectedRoute>
                  <AdminEventParticipants />
                </AdminProtectedRoute>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </Router>
    </ErrorBoundary>
  );
}

export default App;
