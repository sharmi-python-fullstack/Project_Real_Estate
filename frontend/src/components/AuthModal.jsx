import React, { useState } from 'react';
import { Bell, CheckCircle, LogOut, Mail, Phone, ShieldCheck, User, X } from 'lucide-react';
import { loginUser, logoutUser, registerUser, updateMyAccount } from '../services/api';

const parseApiError = (error) => {
  const data = error?.response?.data;
  if (!data) return 'Unable to reach the server. Please try again.';
  if (typeof data.detail === 'string') return data.detail;
  const firstEntry = Object.entries(data)[0];
  if (!firstEntry) return 'Request failed. Please check your inputs.';
  const [field, messages] = firstEntry;
  const text = Array.isArray(messages) ? messages[0] : messages;
  return `${field.replaceAll('_', ' ')}: ${text}`;
};

const AuthModal = ({
  initialTab = 'login',
  accountData,
  onClose,
  onAuthSuccess,
  onLogoutSuccess,
  onRefreshAccount,
}) => {
  const [tab, setTab] = useState(accountData?.user ? 'account' : initialTab);
  const [registerForm, setRegisterForm] = useState({
    full_name: '',
    email: '',
    mobile_number: '',
    password: '',
  });
  const [loginForm, setLoginForm] = useState({ email: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  const [error, setError] = useState('');

  const handleRegister = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');
    setStatusMessage('');
    try {
      const response = await registerUser(registerForm);
      setStatusMessage(response.message);
      await onAuthSuccess(response);
      setTab('account');
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');
    setStatusMessage('');
    try {
      const response = await loginUser(loginForm);
      setStatusMessage(response.message);
      await onAuthSuccess(response);
      setTab('account');
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    setLoading(true);
    await logoutUser();
    onLogoutSuccess();
    setLoading(false);
    onClose();
  };

  const handleTogglePreference = async (field) => {
    if (!accountData?.user) return;
    setLoading(true);
    setError('');
    try {
      await updateMyAccount({ [field]: !accountData.user[field] });
      await onRefreshAccount();
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const user = accountData?.user;
  const inquiries = accountData?.inquiries || [];
  const notifications = accountData?.notifications || [];

  return (
    <div
      className="fixed inset-0 z-[70] bg-black/65 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-label="Registered Account and Updates"
    >
      <div className="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl">
        <div className="sticky top-0 bg-primary-900 text-white px-6 py-4 flex items-center justify-between rounded-t-2xl">
          <div className="flex items-center gap-2">
            <User className="w-5 h-5 text-accent-400" />
            <h2 className="text-xl font-bold">
              {user ? `Welcome, ${user.full_name}` : 'Registered User Portal'}
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close account modal"
            className="p-1.5 rounded-full hover:bg-white/10 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 space-y-5">
          {!user && (
            <div className="flex border-b border-gray-200 gap-2">
              <button
                type="button"
                onClick={() => { setTab('login'); setError(''); setStatusMessage(''); }}
                className={`px-4 py-2 font-semibold border-b-2 transition-colors ${
                  tab === 'login' ? 'border-accent-600 text-accent-700' : 'border-transparent text-gray-500 hover:text-gray-800'
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                onClick={() => { setTab('register'); setError(''); setStatusMessage(''); }}
                className={`px-4 py-2 font-semibold border-b-2 transition-colors ${
                  tab === 'register' ? 'border-accent-600 text-accent-700' : 'border-transparent text-gray-500 hover:text-gray-800'
                }`}
              >
                Register Account
              </button>
            </div>
          )}

          {statusMessage && (
            <div role="status" className="bg-green-50 border border-green-300 text-green-800 px-4 py-3 rounded-lg text-sm flex items-start gap-2">
              <CheckCircle className="w-5 h-5 text-green-600 shrink-0 mt-0.5" />
              <span>{statusMessage}</span>
            </div>
          )}
          {error && (
            <div role="alert" className="bg-red-50 border border-red-300 text-red-700 px-4 py-3 rounded-lg text-sm">
              {error}
            </div>
          )}

          {!user && tab === 'login' && (
            <form onSubmit={handleLogin} className="space-y-4">
              <p className="text-sm text-gray-600">
                Sign in with your registered email to auto-fill property bookings and view all compulsory Email &amp; Mobile SMS updates.
              </p>
              <label className="block text-sm font-medium text-gray-700">
                Registered Email *
                <input
                  type="email"
                  required
                  value={loginForm.email}
                  onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })}
                  className="mt-1.5 w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
                />
              </label>
              <label className="block text-sm font-medium text-gray-700">
                Password *
                <input
                  type="password"
                  required
                  value={loginForm.password}
                  onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                  className="mt-1.5 w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
                />
              </label>
              <button type="submit" disabled={loading} className="w-full btn-primary">
                {loading ? 'Signing In...' : 'Sign In'}
              </button>
            </form>
          )}

          {!user && tab === 'register' && (
            <form onSubmit={handleRegister} className="space-y-4">
              <div className="bg-accent-50 border border-accent-200 rounded-lg p-3 text-sm text-accent-900 flex items-start gap-2">
                <ShieldCheck className="w-5 h-5 text-accent-600 shrink-0 mt-0.5" />
                <span>
                  Both <strong>Email</strong> and <strong>Mobile Number</strong> are compulsory. Every property option you choose (Buying, Selling, Renting, Scheduling a Tour, or Booking) sends updates to both!
                </span>
              </div>
              <label className="block text-sm font-medium text-gray-700">
                Full Name *
                <input
                  type="text"
                  required
                  value={registerForm.full_name}
                  onChange={(e) => setRegisterForm({ ...registerForm, full_name: e.target.value })}
                  placeholder="John Doe"
                  className="mt-1.5 w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
                />
              </label>
              <label className="block text-sm font-medium text-gray-700">
                Email Address *
                <input
                  type="email"
                  required
                  value={registerForm.email}
                  onChange={(e) => setRegisterForm({ ...registerForm, email: e.target.value })}
                  placeholder="you@example.com"
                  className="mt-1.5 w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
                />
              </label>
              <label className="block text-sm font-medium text-gray-700">
                Mobile Number *
                <input
                  type="tel"
                  required
                  value={registerForm.mobile_number}
                  onChange={(e) => setRegisterForm({ ...registerForm, mobile_number: e.target.value })}
                  placeholder="+1 (555) 123-4567"
                  className="mt-1.5 w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
                />
              </label>
              <label className="block text-sm font-medium text-gray-700">
                Password (min 6 characters) *
                <input
                  type="password"
                  required
                  minLength={6}
                  value={registerForm.password}
                  onChange={(e) => setRegisterForm({ ...registerForm, password: e.target.value })}
                  className="mt-1.5 w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
                />
              </label>
              <button type="submit" disabled={loading} className="w-full btn-primary">
                {loading ? 'Creating Account...' : 'Create Registered Account'}
              </button>
            </form>
          )}

          {user && (
            <div className="space-y-6">
              <div className="bg-gray-50 rounded-xl p-4 border border-gray-200 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div className="space-y-1 text-sm">
                  <div className="flex items-center gap-2 text-primary-900 font-semibold">
                    <Mail className="w-4 h-4 text-accent-600" />
                    <span>{user.email}</span>
                  </div>
                  <div className="flex items-center gap-2 text-primary-800 font-medium">
                    <Phone className="w-4 h-4 text-accent-600" />
                    <span>{user.mobile_number}</span>
                  </div>
                  <div className="flex flex-wrap gap-3 pt-2">
                    <button
                      type="button"
                      onClick={() => handleTogglePreference('email_updates_enabled')}
                      disabled={loading}
                      className={`text-xs px-3 py-1 rounded-full font-medium border ${
                        user.email_updates_enabled
                          ? 'bg-green-100 text-green-800 border-green-300'
                          : 'bg-gray-100 text-gray-600 border-gray-300'
                      }`}
                    >
                      Email Updates: {user.email_updates_enabled ? 'Active' : 'Paused'}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleTogglePreference('sms_updates_enabled')}
                      disabled={loading}
                      className={`text-xs px-3 py-1 rounded-full font-medium border ${
                        user.sms_updates_enabled
                          ? 'bg-green-100 text-green-800 border-green-300'
                          : 'bg-gray-100 text-gray-600 border-gray-300'
                      }`}
                    >
                      Mobile SMS Updates: {user.sms_updates_enabled ? 'Active' : 'Paused'}
                    </button>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={handleLogout}
                  disabled={loading}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-100 text-sm font-medium self-start"
                >
                  <LogOut className="w-4 h-4" />
                  <span>Sign Out</span>
                </button>
              </div>

              <div>
                <h3 className="text-lg font-bold text-primary-900 mb-3">
                  Your Property Inquiries &amp; Bookings ({inquiries.length})
                </h3>
                {inquiries.length === 0 ? (
                  <p className="text-sm text-gray-500">No property requests submitted yet. Use the Contact form or AI Assistant to submit one.</p>
                ) : (
                  <div className="space-y-3">
                    {inquiries.map((inq) => (
                      <div key={inq.id} className="border border-gray-200 rounded-xl p-4 bg-white">
                        <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
                          <span className="font-semibold text-primary-900">
                            {inq.inquiry_type_label} {inq.property_title ? `— ${inq.property_title}` : ''}
                          </span>
                          <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-accent-100 text-accent-800">
                            {inq.stage_label}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 mb-2">{inq.message}</p>
                        <div className="text-xs text-gray-500 flex flex-wrap gap-4">
                          <span>Source: {inq.source === 'AI_CHATBOT' ? 'AI Chatbot' : 'Contact Form'}</span>
                          <span>Email sent: {inq.last_stage_email_sent_at ? 'Yes' : 'Pending'}</span>
                          <span>Mobile SMS sent: {inq.last_sms_sent_at ? 'Yes' : 'Pending'}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <h3 className="text-lg font-bold text-primary-900 mb-3 flex items-center gap-2">
                  <Bell className="w-5 h-5 text-accent-600" />
                  <span>Email &amp; Mobile Notification History ({notifications.length})</span>
                </h3>
                {notifications.length === 0 ? (
                  <p className="text-sm text-gray-500">Notifications sent to your email and mobile number will appear here.</p>
                ) : (
                  <div className="space-y-2 max-h-60 overflow-y-auto pr-1">
                    {notifications.map((note) => (
                      <div key={note.id} className="border border-gray-200 rounded-lg p-3 text-xs bg-gray-50">
                        <div className="flex items-center justify-between gap-2 mb-1">
                          <span className="font-bold text-primary-900">
                            [{note.channel_label}] → {note.recipient}
                          </span>
                          <span className="px-2 py-0.5 rounded bg-primary-100 text-primary-800 font-medium">
                            {note.status_label}
                          </span>
                        </div>
                        {note.subject && <div className="font-semibold text-gray-800">{note.subject}</div>}
                        <p className="text-gray-600 whitespace-pre-line mt-1">{note.message}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AuthModal;
