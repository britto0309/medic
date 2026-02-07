// Root shell that renders the primary MedIntel experience with navigation
import { useState, useEffect } from 'react';
import ChatPage from './pages/ChatPage.jsx';
import NearbyPage from './pages/NearbyPage.jsx';
import FeverDiagnosis from './pages/FeverDiagnosis.jsx';
import MedicalPrediction from './pages/MedicalPrediction.jsx';
import PatientDashboard from './pages/PatientDashboard.jsx';
import Login from './pages/Login.jsx';
import Signup from './pages/Signup.jsx';

function App() {
  const [activeView, setActiveView] = useState('dashboard'); // 'dashboard', 'chat', 'nearby', 'fever', or 'prediction'
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [showSignup, setShowSignup] = useState(false);
  const [user, setUser] = useState(null);

  // Check authentication on mount
  useEffect(() => {
    const token = localStorage.getItem('token');
    const storedUser = localStorage.getItem('user');
    
    if (token && storedUser) {
      setIsAuthenticated(true);
      setUser(JSON.parse(storedUser));
    }
  }, []);

  const handleLoginSuccess = (data) => {
    setIsAuthenticated(true);
    setUser(data.user);
  };

  const handleSignupSuccess = (data) => {
    setIsAuthenticated(true);
    setUser(data.user);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setIsAuthenticated(false);
    setUser(null);
  };

  // Show login/signup if not authenticated
  if (!isAuthenticated) {
    if (showSignup) {
      return <Signup onSignupSuccess={handleSignupSuccess} onSwitchToLogin={() => setShowSignup(false)} />;
    } else {
      return <Login onLoginSuccess={handleLoginSuccess} onSwitchToSignup={() => setShowSignup(true)} />;
    }
  }

  return (
    <div className="flex h-screen flex-col">
      {/* Navigation Bar */}
      <nav className="flex items-center justify-between border-b border-white/10 bg-background/80 px-6 py-4 backdrop-blur-xl">
        <div className="flex items-center gap-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-primary to-primary/60">
            <span className="text-xl">🏥</span>
          </div>
          <h1 className="text-xl font-bold text-white">MedIntel</h1>
          {user && (
            <span className="ml-4 text-sm text-white/70">
              Welcome, {user.name || user.email}
            </span>
          )}
        </div>

        <div className="flex items-center gap-4">
          <div className="flex gap-2 rounded-2xl border border-white/10 bg-white/5 p-1">
            <button
              onClick={() => setActiveView('dashboard')}
              className={`rounded-xl px-6 py-2 text-sm font-semibold transition ${
                activeView === 'dashboard'
                  ? 'bg-primary text-background'
                  : 'text-white/70 hover:text-white'
              }`}
            >
              📊 Dashboard
            </button>
            <button
              onClick={() => setActiveView('chat')}
              className={`rounded-xl px-6 py-2 text-sm font-semibold transition ${
                activeView === 'chat'
                  ? 'bg-primary text-background'
                  : 'text-white/70 hover:text-white'
              }`}
            >
              💬 Chat
            </button>
            <button
              onClick={() => setActiveView('prediction')}
              className={`rounded-xl px-6 py-2 text-sm font-semibold transition ${
                activeView === 'prediction'
                  ? 'bg-primary text-background'
                  : 'text-white/70 hover:text-white'
              }`}
            >
              🤖 AI Predict
            </button>
            <button
              onClick={() => setActiveView('fever')}
              className={`rounded-xl px-6 py-2 text-sm font-semibold transition ${
                activeView === 'fever'
                  ? 'bg-primary text-background'
                  : 'text-white/70 hover:text-white'
              }`}
            >
              🌡️ Fever
            </button>
            <button
              onClick={() => setActiveView('nearby')}
              className={`rounded-xl px-6 py-2 text-sm font-semibold transition ${
                activeView === 'nearby'
                  ? 'bg-primary text-background'
                  : 'text-white/70 hover:text-white'
              }`}
            >
              🗺️ Nearby
            </button>
          </div>

          <button
            onClick={handleLogout}
            className="rounded-xl px-4 py-2 text-sm font-semibold text-white/70 hover:text-white hover:bg-white/5 transition"
          >
            🚪 Logout
          </button>
        </div>
      </nav>

      {/* Content */}
      <div className="flex-1 overflow-y-auto">
        {activeView === 'dashboard' ? (
          <PatientDashboard />
        ) : activeView === 'chat' ? (
          <ChatPage />
        ) : activeView === 'prediction' ? (
          <MedicalPrediction />
        ) : activeView === 'fever' ? (
          <FeverDiagnosis />
        ) : (
          <NearbyPage />
        )}
      </div>
    </div>
  );
}

export default App;
