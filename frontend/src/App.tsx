import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { MoodProvider } from './context/MoodContext';
import { AuthProvider } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { MoodOrb } from './components/MoodOrb';
import { Home } from './pages/Home';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Dashboard } from './pages/Dashboard';
import { Chat } from './pages/Chat';
import { Meditation } from './pages/Meditation';
import { Journal } from './pages/Journal';
import { Settings } from './pages/Settings';

function App() {
  return (
    <Router>
      <AuthProvider>
        <MoodProvider>
          <div className="min-h-screen flex flex-col">
            <Navbar />
            <main className="flex-1">
              <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route path="/dashboard" element={<Dashboard />} />
                <Route path="/chat" element={<Chat />} />
                <Route path="/meditation" element={<Meditation />} />
                <Route path="/journal" element={<Journal />} />
                <Route path="/settings" element={<Settings />} />
              </Routes>
            </main>
            <Footer />
            <MoodOrb />
          </div>
        </MoodProvider>
      </AuthProvider>
    </Router>
  );
}

export default App;
