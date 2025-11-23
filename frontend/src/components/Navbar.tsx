import { Link, useLocation, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { BrainIcon, Menu, X, Bell, Settings, LogOut } from 'lucide-react';
import { useState } from 'react';
import { useAuth } from '../context/AuthContext';

export const Navbar = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const isHome = location.pathname === '/';
  const isAuthPage = location.pathname === '/login' || location.pathname === '/register';
  const isRegistered = !isHome && !isAuthPage;

  // Hide navbar on login and register pages
  if (isAuthPage) return null;

  return (
    <motion.nav
      className="fixed top-0 left-0 right-0 z-40 backdrop-blur-md bg-white/70 border-b border-gray-200/50"
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2 group">
            <motion.div whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.95 }}>
              <BrainIcon className="w-6 h-6 text-teal-500 group-hover:text-teal-600 transition-colors" />
            </motion.div>
            <span className="text-xl font-semibold text-gray-800">MindMate</span>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-6">
            {isHome ? (
              <>
                <Link to="/login" className="text-gray-600 hover:text-gray-900">Sign In</Link>
                <Link to="/register" className="text-teal-600 font-medium hover:text-teal-700">Get Started</Link>
              </>
            ) : (
              <>
                <Link to="/dashboard" className="text-gray-600 hover:text-gray-900">Dashboard</Link>
                <Link to="/chat" className="text-gray-600 hover:text-gray-900">Chat</Link>
                <Link to="/meditation" className="text-gray-600 hover:text-gray-900">Meditation</Link>
                <Link to="/journal" className="text-gray-600 hover:text-gray-900">Journal</Link>
                {/* Removed Settings link */}
              </>
            )}
          </div>

          {/* Right Side: Only show when registered */}
          {isRegistered && (
            <div className="flex items-center space-x-4 relative">
              {/* Notifications */}
              <button className="relative p-2 rounded hover:bg-gray-100" title="Notifications">
                <Bell className="w-5 h-5" />
                <span className="absolute top-1 right-1 bg-red-500 text-xs text-white rounded-full px-1">3</span>
              </button>
              {/* User Avatar & Dropdown */}
              <div className="hidden md:flex items-center space-x-2">
                <button
                  className="flex items-center space-x-2 focus:outline-none"
                  onClick={() => setProfileMenuOpen((open) => !open)}
                >
                  <img src="/avatar.png" alt="User" className="h-8 w-8 rounded-full" />
                  <span className="text-gray-700">Hi, {user?.email?.split('@')[0] || 'User'}</span>
                </button>
                {profileMenuOpen && (
                  <div className="absolute right-0 top-12 mt-2 w-40 bg-white border rounded shadow-lg z-50">
                    <Link
                      to="/settings"
                      className="flex items-center px-4 py-2 hover:bg-gray-100 text-gray-700"
                      onClick={() => setProfileMenuOpen(false)}
                    >
                      <Settings className="w-4 h-4 mr-2" />
                      Settings
                    </Link>
                    <button
                      className="flex items-center w-full px-4 py-2 hover:bg-gray-100 text-gray-700"
                      onClick={async () => {
                        setProfileMenuOpen(false);
                        await logout();
                        navigate('/');
                      }}
                    >
                      <LogOut className="w-4 h-4 mr-2" />
                      Sign Out
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Hamburger for mobile */}
          <button className="md:hidden p-2" onClick={() => setIsOpen(!isOpen)}>
            {isOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {isOpen && (
        <motion.div
          className="md:hidden bg-white/95 backdrop-blur-lg border-t border-gray-200"
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
        >
          <div className="px-4 py-4 space-y-3">
            {isHome ? (
              <>
                <Link
                  to="/login"
                  className="block py-2 text-gray-600 hover:text-gray-900"
                  onClick={() => setIsOpen(false)}
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="block py-2 text-teal-600 font-medium hover:text-teal-700"
                  onClick={() => setIsOpen(false)}
                >
                  Get Started
                </Link>
              </>
            ) : (
              <>
                <Link
                  to="/dashboard"
                  className="block py-2 text-gray-600 hover:text-gray-900"
                  onClick={() => setIsOpen(false)}
                >
                  Dashboard
                </Link>
                <Link
                  to="/chat"
                  className="block py-2 text-gray-600 hover:text-gray-900"
                  onClick={() => setIsOpen(false)}
                >
                  Chat
                </Link>
                <Link
                  to="/meditation"
                  className="block py-2 text-gray-600 hover:text-gray-900"
                  onClick={() => setIsOpen(false)}
                >
                  Meditation
                </Link>
                <Link
                  to="/journal"
                  className="block py-2 text-gray-600 hover:text-gray-900"
                  onClick={() => setIsOpen(false)}
                >
                  Journal
                </Link>
                {/* Removed Settings link */}
              </>
            )}
            {/* Mobile User Avatar and Notifications: Only show when registered */}
            {isRegistered && (
              <div className="flex items-center space-x-2 mt-4 relative">
                <button
                  className="flex items-center space-x-2 focus:outline-none"
                  onClick={() => setProfileMenuOpen((open) => !open)}
                >
                  <img src="/avatar.png" alt="User" className="h-8 w-8 rounded-full" />
                  <span className="text-gray-700">Hi, {user?.email?.split('@')[0] || 'User'}</span>
                </button>
                {profileMenuOpen && (
                  <div className="absolute right-0 top-12 mt-2 w-40 bg-white border rounded shadow-lg z-50">
                    <Link
                      to="/settings"
                      className="flex items-center px-4 py-2 hover:bg-gray-100 text-gray-700"
                      onClick={() => setProfileMenuOpen(false)}
                    >
                      <Settings className="w-4 h-4 mr-2" />
                      Settings
                    </Link>
                    <button
                      className="flex items-center w-full px-4 py-2 hover:bg-gray-100 text-gray-700"
                      onClick={async () => {
                        setProfileMenuOpen(false);
                        await logout();
                        navigate('/');
                      }}
                    >
                      <LogOut className="w-4 h-4 mr-2" />
                      Sign Out
                    </button>
                  </div>
                )}
                <button className="relative p-2 rounded hover:bg-gray-100" title="Notifications">
                  <Bell className="w-5 h-5" />
                  <span className="absolute top-1 right-1 bg-red-500 text-xs text-white rounded-full px-1">3</span>
                </button>
              </div>
            )}
          </div>
        </motion.div>
      )}
    </motion.nav>
  );
};
