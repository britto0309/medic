import React, { useState } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';

const Signup = ({ onSignupSuccess, onSwitchToLogin }) => {
  const [formData, setFormData] = useState({
    email: '',
    phone: '',
    password: '',
    name: '',
    has_bp: false,
    has_sugar: false
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    // Validation: Check at least email OR phone is provided
    if (!formData.email && !formData.phone) {
      setError('Please provide either an email address or phone number');
      setLoading(false);
      return;
    }

    // Validation: Check email format if provided
    if (formData.email && !formData.email.includes('@')) {
      setError('Please enter a valid email address');
      setLoading(false);
      return;
    }

    // Validation: Check phone format if provided
    if (formData.phone) {
      const phoneDigits = formData.phone.replace(/\D/g, '');
      if (phoneDigits.length < 10) {
        setError('Please enter a valid 10-digit phone number');
        setLoading(false);
        return;
      }
    }

    // Validation: Check at least one disease selected
    if (!formData.has_bp && !formData.has_sugar) {
      setError('Please select at least one disease to monitor (BP or Sugar)');
      setLoading(false);
      return;
    }

    // Validation: Check password length
    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters long');
      setLoading(false);
      return;
    }

    try {
      console.log('Sending signup request:', { ...formData, password: '***' });
      
      // Prepare data - send only non-empty fields
      const signupData = {
        password: formData.password,
        has_bp: formData.has_bp,
        has_sugar: formData.has_sugar
      };
      
      if (formData.email) signupData.email = formData.email;
      if (formData.phone) signupData.phone = formData.phone;
      if (formData.name) signupData.name = formData.name;
      
      const response = await axios.post('http://localhost:8000/api/v1/auth/signup', signupData);
      
      console.log('Signup successful:', response.data);

      // Store token in localStorage
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data.user));

      // Call success callback
      onSignupSuccess(response.data);
    } catch (err) {
      console.error('Signup error:', err);
      
      // Extract error message from various possible error formats
      let errorMessage = 'Signup failed. Please try again.';
      
      if (err.response) {
        // Server responded with an error status
        console.error('Error response:', err.response.data);
        
        if (err.response.data?.detail) {
          errorMessage = err.response.data.detail;
        } else if (err.response.data?.message) {
          errorMessage = err.response.data.message;
        } else if (typeof err.response.data === 'string') {
          errorMessage = err.response.data;
        }
      } else if (err.request) {
        // Request was made but no response received
        console.error('No response received:', err.request);
        errorMessage = 'Cannot connect to server. Please check if the backend is running.';
      } else {
        // Something else happened
        console.error('Error:', err.message);
        errorMessage = err.message || 'An unexpected error occurred.';
      }
      
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-8 w-full max-w-md"
      >
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">🏥 MedIntel</h1>
          <p className="text-white/70">Create your account to get started.</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm text-white/70 mb-2">Email</label>
            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-white/30 focus:outline-none focus:border-purple-500"
              placeholder="your@email.com"
            />
          </div>

          {/* OR Divider */}
          <div className="relative flex items-center justify-center py-2">
            <div className="absolute w-full border-t border-white/10"></div>
            <span className="relative bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 px-4 text-white/50 text-sm font-semibold">OR</span>
          </div>

          {/* Phone Number */}
          <div>
            <label className="block text-sm text-white/70 mb-2">Phone Number</label>
            <div className="flex items-center space-x-2">
              <div className="flex-shrink-0 bg-white/5 border border-white/10 rounded-lg px-3 py-3 text-white/70 text-sm font-mono">
                +91
              </div>
              <input
                type="tel"
                name="phone"
                value={formData.phone}
                onChange={(e) => {
                  const value = e.target.value.replace(/\D/g, '').slice(0, 10);
                  setFormData(prev => ({ ...prev, phone: value }));
                }}
                className="flex-1 bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-white/30 focus:outline-none focus:border-purple-500"
                placeholder="9876543210"
                maxLength={10}
              />
            </div>
            <p className="text-xs text-white/40 mt-1">💡 Patients without email can use phone number</p>
          </div>

          <div>
            <label className="block text-sm text-white/70 mb-2">Password *</label>
            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              required
              minLength={6}
              className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-white/30 focus:outline-none focus:border-purple-500"
              placeholder="••••••••"
            />
            <p className="text-xs text-white/50 mt-1">Minimum 6 characters</p>
          </div>

          <div>
            <label className="block text-sm text-white/70 mb-2">Name (Optional)</label>
            <input
              type="text"
              name="name"
              value={formData.name}
              onChange={handleChange}
              className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-white/30 focus:outline-none focus:border-purple-500"
              placeholder="Your name"
            />
          </div>

          <div>
            <label className="block text-sm text-white/70 mb-3">Diseases to Monitor *</label>
            <div className="space-y-3">
              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="checkbox"
                  name="has_bp"
                  checked={formData.has_bp}
                  onChange={handleChange}
                  className="w-5 h-5 rounded border-white/10 bg-white/5 text-purple-500 focus:ring-purple-500 focus:ring-offset-0"
                />
                <span className="text-white">Blood Pressure (BP)</span>
              </label>

              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="checkbox"
                  name="has_sugar"
                  checked={formData.has_sugar}
                  onChange={handleChange}
                  className="w-5 h-5 rounded border-white/10 bg-white/5 text-purple-500 focus:ring-purple-500 focus:ring-offset-0"
                />
                <span className="text-white">Blood Sugar</span>
              </label>
            </div>
          </div>

          {error && (
            <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
              ❌ {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className={`w-full py-3 rounded-lg font-bold text-lg transition-all ${
              loading
                ? 'bg-gray-500 cursor-not-allowed'
                : 'bg-gradient-to-r from-purple-500 to-pink-500 hover:shadow-lg hover:shadow-purple-500/50'
            } text-white`}
          >
            {loading ? '🔄 Creating account...' : '✨ Sign Up'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <p className="text-white/70">
            Already have an account?{' '}
            <button
              onClick={onSwitchToLogin}
              className="text-purple-400 hover:text-purple-300 font-semibold"
            >
              Login
            </button>
          </p>
        </div>
      </motion.div>
    </div>
  );
};

export default Signup;
