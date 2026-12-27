import React, { useEffect, useRef, useState } from 'react';
import { Bot, Calendar, CheckCircle, LoaderCircle, MessageCircle, Send, X } from 'lucide-react';
import { createInquiry, getMediaUrl, sendAssistantMessage } from '../services/api';
import { contentText } from '../services/content';

const defaultSuggestions = [
  'Show all properties',
  'Properties in Chicago',
  'Properties under $800k',
  'Book a property',
  'Meet our agents',
  'Our services',
];

const fallbackInquiryOptions = [
  { code: 'BOOK_PROPERTY', label: 'Booking a Property' },
  { code: 'SCHEDULE_TOUR', label: 'Scheduling a Tour' },
  { code: 'BUY', label: 'Buying a Property' },
  { code: 'RENT', label: 'Renting a Property' },
  { code: 'SELL', label: 'Selling a Property' },
];

const PropertyAssistant = ({
  settings,
  properties = [],
  currentUser = null,
  onViewProperty,
  onOpenLegal,
  onInquiryCreated,
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([]);
  const [suggestions, setSuggestions] = useState(defaultSuggestions);
  const [bookingState, setBookingState] = useState(null);
  const [bookingForm, setBookingForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    inquiry_type: 'BOOK_PROPERTY',
    property_id: '',
    message: '',
  });
  const [bookingError, setBookingError] = useState('');
  const messagesEndRef = useRef(null);

  useEffect(() => {
    const welcomeText =
      settings?.assistant_welcome_text ||
      'Ask me about our properties, prices, cities, neighborhoods, agents, services, or search and book a property directly here.';
    setMessages((prev) =>
      prev.length === 0
        ? [{ id: 'welcome', role: 'assistant', text: welcomeText, properties: [], agents: [] }]
        : prev
    );
  }, [settings?.assistant_welcome_text]);

  useEffect(() => {
    if (!currentUser) return;
    setBookingForm((prev) => ({
      ...prev,
      full_name: prev.full_name || currentUser.full_name || '',
      email: prev.email || currentUser.email || '',
      phone: prev.phone || currentUser.mobile_number || '',
    }));
  }, [currentUser]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, bookingState, isOpen]);

  const openInlineBooking = (property, inquiryType = 'BOOK_PROPERTY') => {
    setBookingError('');
    setBookingState({ property, inquiryType });
    setBookingForm({
      full_name: currentUser?.full_name || '',
      email: currentUser?.email || '',
      phone: currentUser?.mobile_number || '',
      inquiry_type: inquiryType,
      property_id: property ? String(property.id) : '',
      message: property
        ? inquiryType === 'SCHEDULE_TOUR'
          ? `Schedule a tour for ${property.title}.`
          : `Booking request for ${property.title}.`
        : '',
    });
  };

  const askAssistant = async (rawText) => {
    const text = rawText.trim();
    if (!text || loading) return;

    const userMsg = { id: `u-${Date.now()}`, role: 'user', text };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    setBookingError('');

    try {
      const response = await sendAssistantMessage(text, bookingState?.property?.id || null);
      const botMsg = {
        id: `a-${Date.now()}`,
        role: 'assistant',
        text: response.reply,
        in_scope: response.in_scope !== false,
        properties: Array.isArray(response.properties) ? response.properties : [],
        agents: Array.isArray(response.agents) ? response.agents : [],
      };
      setMessages((prev) => [...prev, botMsg]);

      if (Array.isArray(response.suggested_prompts) && response.suggested_prompts.length > 0) {
        setSuggestions(response.suggested_prompts);
      }

      if (response.action?.type === 'OPEN_BOOKING_FORM') {
        openInlineBooking(response.action.property || null, response.action.inquiry_type || 'BOOK_PROPERTY');
      } else if (response.action?.type === 'OPEN_LEGAL' && response.action.document) {
        onOpenLegal?.(response.action.document);
      }
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          text: 'I ran into a temporary connection issue. Please try again in a moment.',
          properties: [],
          agents: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleChatSubmit = (event) => {
    event.preventDefault();
    askAssistant(input);
  };

  const handleBookingSubmit = async (event) => {
    event.preventDefault();
    if (bookingForm.inquiry_type === 'BOOK_PROPERTY' && !bookingForm.property_id) {
      setBookingError('Please select a property to complete your booking.');
      return;
    }

    setLoading(true);
    setBookingError('');
    try {
      const res = await createInquiry({
        full_name: bookingForm.full_name,
        email: bookingForm.email,
        phone: bookingForm.phone,
        inquiry_type: bookingForm.inquiry_type,
        property: bookingForm.property_id ? Number(bookingForm.property_id) : null,
        message: bookingForm.message || `Submitted via Nelo AI Property Assistant`,
        source: 'AI_CHATBOT',
      });

      const emailTarget = res.notifications_sent?.email || bookingForm.email;
      const phoneTarget = res.notifications_sent?.mobile || bookingForm.phone;
      const emailStatus = res.email_status || res.notifications_sent?.email_status || 'SENT';
      const smsStatus = res.sms_status || res.notifications_sent?.sms_status || 'SENT';

      setMessages((prev) => [
        ...prev,
        {
          id: `booked-${Date.now()}`,
          role: 'assistant',
          text:
            `${res.message}\n\n` +
            `Notification delivery status:\n` +
            `• Email (${emailTarget}): ${emailStatus}\n` +
            `• Mobile SMS (${phoneTarget}): ${smsStatus}` +
            (emailStatus === 'SIMULATED' || smsStatus === 'SIMULATED'
              ? '\n\n(Saved to backend Notification Logs; configure live SMTP/SMS keys on Render for external delivery.)'
              : ''),
          isBookingSuccess: true,
          properties: [],
          agents: [],
        },
      ]);
      setBookingState(null);
      onInquiryCreated?.();
    } catch (error) {
      const details = error.response?.data;
      if (details && typeof details === 'object') {
        const firstEntry = Object.entries(details)[0];
        if (firstEntry) {
          const [field, msg] = firstEntry;
          setBookingError(`${field.replaceAll('_', ' ')}: ${Array.isArray(msg) ? msg[0] : msg}`);
        } else {
          setBookingError('Could not submit request. Please check your details.');
        }
      } else {
        setBookingError('Could not submit request. Please check your email and mobile number.');
      }
    } finally {
      setLoading(false);
    }
  };

  const inquiryOptions = settings?.inquiry_types?.length ? settings.inquiry_types : fallbackInquiryOptions;

  return (
    <div className="fixed bottom-5 left-5 z-50">
      {isOpen && (
        <div className="mb-3 w-[min(26rem,calc(100vw-2.5rem))] h-[min(36rem,78vh)] flex flex-col rounded-2xl bg-white shadow-2xl border border-gray-200 overflow-hidden">
          <div className="bg-primary-900 text-white px-4 py-3.5 flex items-center justify-between gap-3 shrink-0">
            <div className="flex items-center gap-2.5">
              <Bot className="w-5 h-5 text-accent-400 shrink-0" />
              <div>
                <h2 className="font-bold text-sm leading-tight">
                  {settings?.assistant_title || 'Nelo AI Property Assistant'}
                </h2>
                <p className="text-[11px] text-gray-300">
                  {contentText(settings, 'assistant-scope-badge', 'Project-Only AI · Email & SMS Enabled')}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setIsOpen(false)}
              aria-label="Close assistant"
              className="p-1 rounded-full hover:bg-white/10 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
            {messages.map((msg) => (
              <div key={msg.id} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                <div
                  className={`max-w-[90%] rounded-2xl px-3.5 py-2.5 text-sm whitespace-pre-line leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-accent-600 text-white rounded-br-sm'
                      : msg.isBookingSuccess
                      ? 'bg-green-50 border border-green-300 text-green-900 rounded-bl-sm'
                      : msg.in_scope === false
                      ? 'bg-amber-50 border border-amber-300 text-amber-900 rounded-bl-sm'
                      : 'bg-white border border-gray-200 text-gray-800 rounded-bl-sm shadow-sm'
                  }`}
                >
                  {msg.isBookingSuccess && (
                    <div className="flex items-center gap-1.5 font-bold text-green-700 mb-1">
                      <CheckCircle className="w-4 h-4" />
                      <span>Confirmed &amp; Updates Sent</span>
                    </div>
                  )}
                  {msg.text}
                </div>

                {msg.properties?.length > 0 && (
                  <div className="w-full space-y-2 mt-2">
                    {msg.properties.map((prop) => {
                      const imgUrl = getMediaUrl(prop.cover_image || prop.cover_image_url);
                      return (
                        <div key={prop.id} className="bg-white border border-gray-200 rounded-xl p-2.5 shadow-sm">
                          <div className="flex gap-2.5 items-center">
                            {imgUrl && (
                              <img
                                src={imgUrl}
                                alt={prop.title}
                                className="w-16 h-16 rounded-lg object-cover shrink-0"
                              />
                            )}
                            <div className="min-w-0 flex-1">
                              <div className="font-semibold text-sm text-primary-900 truncate">{prop.title}</div>
                              <div className="text-xs text-gray-600">
                                {prop.city} · ${Number(prop.price).toLocaleString()}
                              </div>
                              <div className="text-[11px] text-gray-500">
                                {prop.bedrooms} bd · {prop.bathrooms} ba · {prop.area_sqft} sqft
                              </div>
                            </div>
                          </div>
                          <div className="flex flex-wrap gap-1.5 mt-2 pt-2 border-t border-gray-100">
                            <button
                              type="button"
                              onClick={() => openInlineBooking(prop, 'BOOK_PROPERTY')}
                              className="flex-1 bg-accent-600 hover:bg-accent-700 text-white text-xs font-semibold py-1.5 px-2.5 rounded-lg transition-colors"
                            >
                              Book Property
                            </button>
                            <button
                              type="button"
                              onClick={() => openInlineBooking(prop, 'SCHEDULE_TOUR')}
                              className="flex-1 bg-primary-700 hover:bg-primary-800 text-white text-xs font-semibold py-1.5 px-2.5 rounded-lg inline-flex items-center justify-center gap-1 transition-colors"
                            >
                              <Calendar className="w-3.5 h-3.5" />
                              <span>Tour</span>
                            </button>
                            {onViewProperty && prop.slug && (
                              <button
                                type="button"
                                onClick={() => onViewProperty(prop.slug)}
                                className="text-xs font-medium px-2.5 py-1.5 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-100"
                              >
                                Details
                              </button>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            ))}

            {bookingState && (
              <form
                onSubmit={handleBookingSubmit}
                className="bg-white border-2 border-accent-500 rounded-xl p-3.5 space-y-2.5 shadow-md"
              >
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold text-primary-900">
                    {bookingState.property ? `Book: ${bookingState.property.title}` : 'Complete Property Request'}
                  </h3>
                  <button
                    type="button"
                    onClick={() => setBookingState(null)}
                    className="text-xs text-gray-500 hover:text-gray-800 underline"
                  >
                    Cancel
                  </button>
                </div>

                {bookingError && (
                  <p role="alert" className="text-xs bg-red-50 text-red-700 border border-red-200 rounded p-2">
                    {bookingError}
                  </p>
                )}

                <select
                  value={bookingForm.inquiry_type}
                  onChange={(e) => setBookingForm({ ...bookingForm, inquiry_type: e.target.value })}
                  className="w-full px-2.5 py-2 text-xs border border-gray-300 rounded-lg bg-white"
                >
                  {inquiryOptions.map((opt) => (
                    <option key={opt.code} value={opt.code}>
                      {opt.label}
                    </option>
                  ))}
                </select>

                <select
                  value={bookingForm.property_id}
                  required={bookingForm.inquiry_type === 'BOOK_PROPERTY'}
                  onChange={(e) => setBookingForm({ ...bookingForm, property_id: e.target.value })}
                  className="w-full px-2.5 py-2 text-xs border border-gray-300 rounded-lg bg-white"
                >
                  <option value="">Select property...</option>
                  {properties.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.title} ({p.city} - ${Number(p.price).toLocaleString()})
                    </option>
                  ))}
                </select>

                <input
                  required
                  placeholder="Full Name *"
                  value={bookingForm.full_name}
                  onChange={(e) => setBookingForm({ ...bookingForm, full_name: e.target.value })}
                  className="w-full px-2.5 py-2 text-xs border border-gray-300 rounded-lg"
                />
                <input
                  required
                  type="email"
                  placeholder="Email Address (for updates) *"
                  value={bookingForm.email}
                  onChange={(e) => setBookingForm({ ...bookingForm, email: e.target.value })}
                  className="w-full px-2.5 py-2 text-xs border border-gray-300 rounded-lg"
                />
                <input
                  required
                  type="tel"
                  placeholder="Mobile Number (for SMS updates) *"
                  value={bookingForm.phone}
                  onChange={(e) => setBookingForm({ ...bookingForm, phone: e.target.value })}
                  className="w-full px-2.5 py-2 text-xs border border-gray-300 rounded-lg"
                />
                <textarea
                  placeholder="Preferred date or notes (optional)"
                  value={bookingForm.message}
                  onChange={(e) => setBookingForm({ ...bookingForm, message: e.target.value })}
                  rows="2"
                  className="w-full px-2.5 py-2 text-xs border border-gray-300 rounded-lg"
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="btn-primary w-full py-2 text-xs flex items-center justify-center gap-1.5"
                >
                  <Send className="w-3.5 h-3.5" />
                  <span>{contentText(settings, 'assistant-send-booking', 'Send booking request')}</span>
                </button>
              </form>
            )}

            {loading && (
              <div className="flex items-center gap-2 text-xs text-gray-500 pl-1">
                <LoaderCircle className="w-4 h-4 animate-spin text-accent-600" />
                <span>Searching Nelo Real Estates database...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="px-3 py-2 bg-white border-t border-gray-100 flex gap-1.5 overflow-x-auto shrink-0">
            {suggestions.map((chip) => (
              <button
                key={chip}
                type="button"
                onClick={() => askAssistant(chip)}
                className="shrink-0 text-[11px] font-medium px-2.5 py-1 rounded-full bg-primary-50 text-primary-800 hover:bg-accent-100 hover:text-accent-800 border border-primary-200 transition-colors"
              >
                {chip}
              </button>
            ))}
          </div>

          <form onSubmit={handleChatSubmit} className="p-3 bg-white border-t border-gray-200 flex gap-2 shrink-0">
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder={contentText(
                settings,
                'assistant-input-placeholder',
                'Ask about properties, agents, services, or type a city to search & book...'
              )}
              className="min-w-0 flex-1 px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              aria-label="Send message to assistant"
              className="btn-primary px-3 py-2 disabled:opacity-50"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}

      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        aria-expanded={isOpen}
        aria-label="Open AI property assistant"
        className="w-14 h-14 rounded-full bg-primary-900 text-white shadow-xl hover:bg-primary-800 transition-colors flex items-center justify-center"
      >
        <MessageCircle className="w-7 h-7" />
      </button>
    </div>
  );
};

export default PropertyAssistant;
