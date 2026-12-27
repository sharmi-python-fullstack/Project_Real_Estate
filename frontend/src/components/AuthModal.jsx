import React, { useEffect, useState } from 'react';
import { Bell, CheckCircle, LogOut, Mail, Phone, ShieldCheck, SlidersHorizontal, User, X } from 'lucide-react';
import {
  fetchStaffInquiries,
  loginUser,
  logoutUser,
  registerUser,
  updateCustomerInquiryStage,
  updateMyAccount,
  updateStaffInquiryStage,
} from '../services/api';

const DEFAULT_STAGE_CHOICES = [
  { code: 'NEW', label: 'New inquiry' },
  { code: 'BUYING', label: 'Buying a property' },
  { code: 'SELLING', label: 'Selling a property' },
  { code: 'RENTING', label: 'Renting a property' },
  { code: 'TOUR_SCHEDULED', label: 'Tour scheduled' },
  { code: 'BOOKED', label: 'Property booked' },
  { code: 'COMPLETED', label: 'Completed' },
  { code: 'CANCELLED', label: 'Cancelled' },
];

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
  stageChoices = DEFAULT_STAGE_CHOICES,
  onClose,
  onAuthSuccess,
  onLogoutSuccess,
  onRefreshAccount,
}) => {
  const user = accountData?.user;
  const [tab, setTab] = useState(user ? (user.is_staff ? 'staff' : 'account') : initialTab);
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

  // Customer inquiry stage edits keyed by inquiry id
  const [stageEdits, setStageEdits] = useState({});
  const [noteEdits, setNoteEdits] = useState({});

  // Staff inquiry manager state
  const [staffInquiries, setStaffInquiries] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [bulkStage, setBulkStage] = useState('COMPLETED');
  const [bulkNote, setBulkNote] = useState('');

  const effectiveStages = accountData?.stage_choices?.length
    ? accountData.stage_choices
    : stageChoices?.length
    ? stageChoices
    : DEFAULT_STAGE_CHOICES;

  const loadStaffList = async () => {
    try {
      const res = await fetchStaffInquiries();
      setStaffInquiries(res.inquiries || []);
    } catch {
      // Ignore if non-staff
    }
  };

  useEffect(() => {
    if (user?.is_staff) {
      loadStaffList();
    }
  }, [user?.is_staff]);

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
      setTab(response.user?.is_staff ? 'staff' : 'account');
      if (response.user?.is_staff) {
        await loadStaffList();
      }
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
    if (!user) return;
    setLoading(true);
    setError('');
    try {
      await updateMyAccount({ [field]: !user[field] });
      await onRefreshAccount();
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleCustomerStageUpdate = async (inquiry, explicitStage = null) => {
    const nextStage = explicitStage || stageEdits[inquiry.id] || inquiry.stage;
    const nextNote = noteEdits[inquiry.id] || '';
    setLoading(true);
    setError('');
    setStatusMessage('');
    try {
      const res = await updateCustomerInquiryStage(inquiry.id, nextStage, nextNote);
      setStatusMessage(
        `${res.message} Email (${inquiry.email}): ${res.email_status} | Mobile SMS (${inquiry.phone}): ${res.sms_status}`
      );
      await onRefreshAccount();
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleStaffStageUpdate = async (inquiry, explicitStage = null) => {
    const nextStage = explicitStage || stageEdits[inquiry.id] || inquiry.stage;
    const nextNote = noteEdits[inquiry.id] || '';
    setLoading(true);
    setError('');
    setStatusMessage('');
    try {
      const res = await updateStaffInquiryStage(inquiry.id, nextStage, nextNote);
      setStatusMessage(
        `${res.message} Email (${inquiry.email}): ${res.email_status} | Mobile SMS (${inquiry.phone}): ${res.sms_status}`
      );
      await loadStaffList();
      await onRefreshAccount();
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleBulkActionSubmit = async (event) => {
    event.preventDefault();
    if (selectedIds.length === 0) {
      setError('Select at least one inquiry checkbox to update.');
      return;
    }
    setLoading(true);
    setError('');
    setStatusMessage('');
    try {
      let updatedCount = 0;
      let lastRes = null;
      for (const id of selectedIds) {
        lastRes = await updateStaffInquiryStage(id, bulkStage, bulkNote);
        updatedCount += 1;
      }
      setStatusMessage(
        `Updated ${updatedCount} inquiry(s) to "${effectiveStages.find((s) => s.code === bulkStage)?.label || bulkStage}". ` +
          (lastRes ? `Last status — Email: ${lastRes.email_status}, Mobile SMS: ${lastRes.sms_status}` : '')
      );
      setSelectedIds([]);
      setBulkNote('');
      await loadStaffList();
      await onRefreshAccount();
    } catch (err) {
      setError(parseApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const toggleSelectAll = () => {
    if (selectedIds.length === staffInquiries.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(staffInquiries.map((inq) => inq.id));
    }
  };

  const toggleSelectOne = (id) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]));
  };

  const inquiries = accountData?.inquiries || [];
  const notifications = accountData?.notifications || [];

  return (
    <div
      className="fixed inset-0 z-[70] bg-black/65 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-label="Registered Account and Stage Updates"
    >
      <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto shadow-2xl">
        <div className="sticky top-0 z-10 bg-primary-900 text-white px-6 py-4 flex items-center justify-between rounded-t-2xl">
          <div className="flex items-center gap-2">
            <User className="w-5 h-5 text-accent-400" />
            <h2 className="text-xl font-bold">
              {user ? `Welcome, ${user.full_name}` : 'User Portal & Stage Updates'}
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
          {!user ? (
            <div className="flex border-b border-gray-200 gap-2">
              <button
                type="button"
                onClick={() => { setTab('login'); setError(''); setStatusMessage(''); }}
                className={`px-4 py-2 font-semibold border-b-2 transition-colors ${
                  tab === 'login' ? 'border-accent-600 text-accent-700' : 'border-transparent text-gray-500 hover:text-gray-800'
                }`}
              >
                Sign In (User / Admin)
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
          ) : (
            <div className="flex flex-wrap border-b border-gray-200 gap-2">
              {user.is_staff && (
                <button
                  type="button"
                  onClick={() => { setTab('staff'); loadStaffList(); }}
                  className={`px-4 py-2 font-semibold border-b-2 inline-flex items-center gap-1.5 transition-colors ${
                    tab === 'staff' ? 'border-accent-600 text-accent-700' : 'border-transparent text-gray-500 hover:text-gray-800'
                  }`}
                >
                  <SlidersHorizontal className="w-4 h-4" />
                  <span>Manage All Stages (Admin)</span>
                </button>
              )}
              <button
                type="button"
                onClick={() => setTab('account')}
                className={`px-4 py-2 font-semibold border-b-2 transition-colors ${
                  tab === 'account' ? 'border-accent-600 text-accent-700' : 'border-transparent text-gray-500 hover:text-gray-800'
                }`}
              >
                My Inquiries &amp; Stage Updates ({inquiries.length})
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
                Sign in with your registered email (or admin username) to view inquiries, update every workflow stage, and trigger compulsory Email &amp; Mobile SMS updates.
              </p>
              <label className="block text-sm font-medium text-gray-700">
                Registered Email or Admin Username *
                <input
                  type="text"
                  required
                  value={loginForm.email}
                  onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })}
                  placeholder="you@example.com or admin"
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
                  Both <strong>Email</strong> and <strong>Mobile Number</strong> are compulsory. Every option and stage update sends notifications to both!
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
                  placeholder="+91 9087563190"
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

          {user && tab === 'staff' && user.is_staff && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm text-gray-600">
                  Update any inquiry across all 8 stages below and dispatch Email + Mobile SMS updates immediately.
                </p>
                <button
                  type="button"
                  onClick={handleLogout}
                  disabled={loading}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-100 text-xs font-medium"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span>Sign Out</span>
                </button>
              </div>

              <form onSubmit={handleBulkActionSubmit} className="bg-gray-50 border border-gray-200 rounded-xl p-3.5 flex flex-wrap items-center gap-2.5">
                <label className="inline-flex items-center gap-2 text-xs font-semibold text-gray-700">
                  <input
                    type="checkbox"
                    checked={staffInquiries.length > 0 && selectedIds.length === staffInquiries.length}
                    onChange={toggleSelectAll}
                  />
                  <span>All ({selectedIds.length}/{staffInquiries.length})</span>
                </label>
                <select
                  aria-label="Bulk action stage"
                  value={bulkStage}
                  onChange={(e) => setBulkStage(e.target.value)}
                  className="px-3 py-2 text-xs border border-gray-300 rounded-lg bg-white"
                >
                  {effectiveStages.map((st) => (
                    <option key={st.code} value={st.code}>
                      Action: Update stage to {st.label}
                    </option>
                  ))}
                </select>
                <input
                  type="text"
                  placeholder="Optional customer note..."
                  value={bulkNote}
                  onChange={(e) => setBulkNote(e.target.value)}
                  className="flex-1 min-w-[160px] px-3 py-2 text-xs border border-gray-300 rounded-lg"
                />
                <button type="submit" disabled={loading || selectedIds.length === 0} className="btn-primary py-2 px-4 text-xs disabled:opacity-50">
                  Go &amp; Notify
                </button>
              </form>

              <div className="space-y-3">
                {staffInquiries.map((inq) => {
                  const currentChoice = stageEdits[inq.id] || inq.stage;
                  return (
                    <div key={inq.id} className="border border-gray-200 rounded-xl p-4 bg-white space-y-3">
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <label className="flex items-start gap-2.5 cursor-pointer">
                          <input
                            type="checkbox"
                            className="mt-1"
                            checked={selectedIds.includes(inq.id)}
                            onChange={() => toggleSelectOne(inq.id)}
                          />
                          <div>
                            <div className="font-bold text-primary-900">
                              {inq.full_name} · <span className="text-accent-700">{inq.inquiry_type_label}</span>
                              {inq.property_title ? ` — ${inq.property_title}` : ''}
                            </div>
                            <div className="text-xs text-gray-600">
                              Email: {inq.email} | Mobile: {inq.phone} | Source: {inq.source}
                            </div>
                          </div>
                        </label>
                        <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-accent-100 text-accent-800">
                          {inq.stage_label}
                        </span>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
                        <select
                          aria-label={`Stage for ${inq.full_name}`}
                          value={currentChoice}
                          onChange={(e) => setStageEdits({ ...stageEdits, [inq.id]: e.target.value })}
                          className="px-3 py-2 text-xs border border-gray-300 rounded-lg bg-white"
                        >
                          {effectiveStages.map((st) => (
                            <option key={st.code} value={st.code}>
                              {st.label}
                            </option>
                          ))}
                        </select>
                        <input
                          type="text"
                          placeholder="Optional note for Email & SMS..."
                          value={noteEdits[inq.id] ?? inq.stage_note ?? ''}
                          onChange={(e) => setNoteEdits({ ...noteEdits, [inq.id]: e.target.value })}
                          className="px-3 py-2 text-xs border border-gray-300 rounded-lg"
                        />
                        <button
                          type="button"
                          disabled={loading}
                          onClick={() => handleStaffStageUpdate(inq)}
                          className="btn-primary py-2 px-3 text-xs"
                        >
                          Update Stage &amp; Send Email + SMS
                        </button>
                      </div>

                      <div className="flex flex-wrap gap-1.5">
                        {effectiveStages.map((st) => (
                          <button
                            key={st.code}
                            type="button"
                            disabled={loading}
                            onClick={() => handleStaffStageUpdate(inq, st.code)}
                            className={`text-[11px] px-2.5 py-1 rounded-full border transition-colors ${
                              inq.stage === st.code
                                ? 'bg-primary-900 text-white border-primary-900 font-semibold'
                                : 'bg-gray-50 text-gray-700 border-gray-200 hover:bg-accent-50 hover:border-accent-400'
                            }`}
                          >
                            {st.label}
                          </button>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {user && tab === 'account' && (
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
                  Your Property Inquiries &amp; Stage Options ({inquiries.length})
                </h3>
                {inquiries.length === 0 ? (
                  <p className="text-sm text-gray-500">No property requests submitted yet. Use the Contact form or AI Assistant to submit one.</p>
                ) : (
                  <div className="space-y-3">
                    {inquiries.map((inq) => {
                      const currentChoice = stageEdits[inq.id] || inq.stage;
                      return (
                        <div key={inq.id} className="border border-gray-200 rounded-xl p-4 bg-white space-y-3">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="font-semibold text-primary-900">
                              {inq.inquiry_type_label} {inq.property_title ? `— ${inq.property_title}` : ''}
                            </span>
                            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-accent-100 text-accent-800">
                              {inq.stage_label}
                            </span>
                          </div>
                          <p className="text-sm text-gray-600">{inq.message}</p>

                          <div className="grid grid-cols-1 md:grid-cols-3 gap-2 pt-2 border-t border-gray-100">
                            <select
                              aria-label={`Select stage for inquiry ${inq.id}`}
                              value={currentChoice}
                              onChange={(e) => setStageEdits({ ...stageEdits, [inq.id]: e.target.value })}
                              className="px-3 py-2 text-xs border border-gray-300 rounded-lg bg-white"
                            >
                              {effectiveStages.map((st) => (
                                <option key={st.code} value={st.code}>
                                  {st.label}
                                </option>
                              ))}
                            </select>
                            <input
                              type="text"
                              placeholder="Optional update note..."
                              value={noteEdits[inq.id] ?? ''}
                              onChange={(e) => setNoteEdits({ ...noteEdits, [inq.id]: e.target.value })}
                              className="px-3 py-2 text-xs border border-gray-300 rounded-lg"
                            />
                            <button
                              type="button"
                              disabled={loading}
                              onClick={() => handleCustomerStageUpdate(inq)}
                              className="btn-primary py-2 px-3 text-xs"
                            >
                              Update Stage &amp; Notify
                            </button>
                          </div>

                          <div className="flex flex-wrap gap-1.5">
                            {effectiveStages.map((st) => (
                              <button
                                key={st.code}
                                type="button"
                                disabled={loading}
                                onClick={() => handleCustomerStageUpdate(inq, st.code)}
                                className={`text-[11px] px-2.5 py-1 rounded-full border transition-colors ${
                                  inq.stage === st.code
                                    ? 'bg-primary-900 text-white border-primary-900 font-semibold'
                                    : 'bg-gray-50 text-gray-700 border-gray-200 hover:bg-accent-50 hover:border-accent-400'
                                }`}
                              >
                                {st.label}
                              </button>
                            ))}
                          </div>
                        </div>
                      );
                    })}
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
