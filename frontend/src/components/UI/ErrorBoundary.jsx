import React from 'react';
import './ErrorBoundary.css';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { 
      hasError: false, 
      error: null,
      errorInfo: null,
      retryCount: 0
    };
  }

  static getDerivedStateFromError(error) {
    // Update state so the next render will show the fallback UI
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    // Log error details for debugging
    console.error('ErrorBoundary caught an error:', error, errorInfo);
    
    // Store error info in state for display
    this.setState({
      error: error,
      errorInfo: errorInfo
    });

    // Log to external service in production
    if (process.env.NODE_ENV === 'production') {
      // In production, you might want to send this to a logging service
      console.log('Production error logged:', { error: error.toString(), errorInfo });
    }
  }

  handleRetry = () => {
    const { retryCount } = this.state;
    
    // Limit retry attempts to prevent infinite loops
    if (retryCount >= 3) {
      console.warn('Max retry attempts reached');
      return;
    }

    this.setState(prevState => ({
      hasError: false,
      error: null,
      errorInfo: null,
      retryCount: prevState.retryCount + 1
    }));
  };

  handleReload = () => {
    // Clear any cached state and reload
    try {
      // Clear localStorage if it might be corrupted
      if (this.state.error && this.state.error.message && this.state.error.message.includes('localStorage')) {
        localStorage.clear();
      }
    } catch (e) {
      console.warn('Failed to clear localStorage:', e);
    }
    
    // Reload the page
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="error-boundary">
          <div className="error-boundary-content pixel-border-simple">
            <h1>Something went wrong</h1>
            <p>An unexpected error occurred. This has been logged for debugging.</p>
            
            {process.env.NODE_ENV === 'development' && this.state.error && (
              <details style={{ margin: '10px 0', padding: '10px', backgroundColor: '#f5f5f5', borderRadius: '4px' }}>
                <summary>Error Details (Development)</summary>
                <pre style={{ fontSize: '12px', whiteSpace: 'pre-wrap' }}>
                  {this.state.error.toString()}
                  {this.state.errorInfo && this.state.errorInfo.componentStack}
                </pre>
              </details>
            )}
            
            <div className="error-boundary-actions">
              <button
                className="pixelated-button"
                onClick={this.handleRetry}
                disabled={this.state.retryCount >= 3}
                style={{ marginRight: '10px' }}
              >
                {this.state.retryCount >= 3 ? 'Max Retries' : 'Try Again'}
              </button>
              
              <button
                className="pixelated-button"
                onClick={this.handleReload}
              >
                Reload Page
              </button>
            </div>
            
            {this.state.retryCount > 0 && (
              <p style={{ fontSize: '12px', color: '#666', marginTop: '10px' }}>
                Retry attempts: {this.state.retryCount}/3
              </p>
            )}
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
