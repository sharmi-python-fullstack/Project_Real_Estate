import React, { useEffect, useState } from 'react';
import { Bell, CheckCircle, Mail, MapPin, Phone, Send } from 'lucide-react';
import { createInquiry } from '../services/api';
import { contentText } from '../services/content';

const defaultPoints = ['Expert Market Knowledge', 'Personalized Service', 'Fast Response Times', 'Proven Track Record'];

const getErrorMessage = (error) => {
  const data = error.response?.data;
  if (!data) return 'Unable to reach the server. Please try again in a moment.';
  if (typeof data.detail === 'string') return data.detail;
  const [field, messages] = Object.entries(data)[0] || [];
  if (field) return `${field.replaceAll('_', ' ')}: ${Array.isArray(messages) ? messages[0] : messages}`;
  return 'We could not submit your inquiry. Please review the form and try again.';
};

const emptyForm = {
  full_name: '', email: '', phone: '', inquiry_type: 'BUY', property: '', message: '',
};

const fallbackInquiryTypes = [
  { code: 'BUY', label: 'Buying a Property' },
  { code: 'SELL', label: 'Selling a Property' },
  { code: 'RENT', label: 'Renting a Property' },
  { code: 'SCHEDULE_TOUR', label: 'Scheduling a Tour' },
  { code: 'BOOK_PROPERTY', label: 'Booking a Property' },
];

const ContactSection = ({
  prefilledProperty = null,
  prefilledInquiryType = null,
  properties = [],
  settings,
  currentUser = null,
  onOpenAuth,
  onInquiryCreated,
}) => {
  const [formData, setFormData] = useState(emptyForm);
  const [loading, setLoading] = useState(false);
  const [successInfo, setSuccessInfo] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!currentUser) return;
    setFormData((current) => ({
      ...current,
      full_name: current.full_name || currentUser.full_name || '',
      email: current.email || currentUser.email || '',
      phone: current.phone || currentUser.mobile_number || '',
    }));
  }, [currentUser]);

  useEffect(() => {
    if (!prefilledProperty && !prefilledInquiryType) return;
    setFormData((current) => {
      const nextType = prefilledInquiryType || current.inquiry_type || 'SCHEDULE_TOUR';
      const nextPropertyId = prefilledProperty ? String(prefilledProperty.id) : current.property;
      const defaultMsg = prefilledProperty
        ? nextType === 'BOOK_PROPERTY'
          ? `I would like to book ${prefilledProperty.title}.`
          : `I would like to schedule a tour for ${prefilledProperty.title}.`
        : current.message;
      return {
        ...current,
        inquiry_type: nextType,
        property: nextPropertyId,
        message: defaultMsg || current.message,
      };
    });
  }, [prefilledProperty, prefilledInquiryType]);

  const handleChange = (event) => {
    setFormData({ ...formData, [event.target.name]: event.target.value });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (formData.inquiry_type === 'BOOK_PROPERTY' && !formData.property) {
      setError('Please select a property before submitting a Booking a Property request.');
      return;
    }

    setLoading(true);
    setError('');
    setSuccessInfo(null);
    try {
      const response = await createInquiry({
        ...formData,
        property: formData.property ? Number(formData.property) : null,
        source: 'CONTACT_FORM',
      });
      setSuccessInfo({
        message: response.message || 'Thank you! We have received your inquiry.',
        email: response.notifications_sent?.email || formData.email,
        mobile: response.notifications_sent?.mobile || formData.phone,
        emailStatus: response.email_status || response.notifications_sent?.email_status || 'SENT',
        smsStatus: response.sms_status || response.notifications_sent?.sms_status || 'SENT',
        emailError: response.email_error || '',
        smsError: response.sms_error || '',
      });
      setFormData({
        ...emptyForm,
        full_name: currentUser?.full_name || '',
        email: currentUser?.email || '',
        phone: currentUser?.mobile_number || '',
      });
      onInquiryCreated?.();
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setLoading(false);
    }
  };

  const whyChooseUsPoints = settings?.why_choose_us_points?.length ? settings.why_choose_us_points : defaultPoints;
  const phone = settings?.contact_phone || '+1 (555) 123-4567';
  const email = settings?.contact_email || 'info@nelorealestates.com';
  const inquiryTypes = settings?.inquiry_types?.length ? settings.inquiry_types : fallbackInquiryTypes;
  const selectedPropertyObj = properties.find((p) => String(p.id) === String(formData.property)) || prefilledProperty;

  return (
    <section id="contact" className="py-20 bg-gray-50">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <h2 className="section-title">{settings?.contact_title || 'Get In Touch'}</h2>
          <p className="section-subtitle">{settings?.contact_subtitle || 'Ready to find your dream property? Contact us today!'}</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 max-w-6xl mx-auto">
          <div>
            <h3 className="text-2xl font-bold text-primary-900 mb-6">{settings?.contact_info_title || 'Contact Information'}</h3>
            <div className="space-y-6 mb-8">
              <div className="flex items-start space-x-4">
                <div className="bg-accent-100 p-3 rounded-lg"><MapPin className="w-6 h-6 text-accent-600" /></div>
                <div>
                  <h4 className="font-semibold text-primary-900 mb-1">{settings?.office_label || 'Our Office'}</h4>
                  <p className="text-gray-600">{settings?.office_address_line_1 || '123 Real Estate Avenue, Suite 100'}</p>
                  <p className="text-gray-600">{settings?.office_address_line_2 || 'New York, NY 10001'}</p>
                </div>
              </div>
              <div className="flex items-start space-x-4">
                <div className="bg-accent-100 p-3 rounded-lg"><Phone className="w-6 h-6 text-accent-600" /></div>
                <div>
                  <h4 className="font-semibold text-primary-900 mb-1">{settings?.phone_label || 'Phone'}</h4>
                  <a href={`tel:${phone}`} className="text-gray-600 hover:text-accent-600">{phone}</a>
                  <p className="text-gray-600">{settings?.office_hours || 'Mon-Fri 9am-6pm'}</p>
                </div>
              </div>
              <div className="flex items-start space-x-4">
                <div className="bg-accent-100 p-3 rounded-lg"><Mail className="w-6 h-6 text-accent-600" /></div>
                <div>
                  <h4 className="font-semibold text-primary-900 mb-1">{settings?.email_label || 'Email'}</h4>
                  <a href={`mailto:${email}`} className="text-gray-600 hover:text-accent-600">{email}</a>
                  <p className="text-gray-600">{settings?.email_response_text || 'We reply within 24 hours'}</p>
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-br from-primary-600 to-primary-800 rounded-xl p-8 text-white">
              <h3 className="text-2xl font-bold mb-4">{settings?.why_choose_us_title || 'Why Choose Us?'}</h3>
              <ul className="space-y-3">
                {whyChooseUsPoints.map((point) => (
                  <li key={point} className="flex items-center">
                    <span className="w-2 h-2 bg-accent-400 rounded-full mr-3" />
                    {point}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-8">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
              <h3 className="text-2xl font-bold text-primary-900">{settings?.contact_form_title || 'Send Us a Message'}</h3>
              {!currentUser && onOpenAuth && (
                <button
                  type="button"
                  onClick={() => onOpenAuth('register')}
                  className="text-xs font-semibold text-accent-700 hover:text-accent-800 underline"
                >
                  Register / Sign In to auto-fill
                </button>
              )}
            </div>

            <div className="bg-primary-50 border border-primary-200 text-primary-800 rounded-lg px-3.5 py-2.5 mb-4 text-xs flex items-start gap-2">
              <Bell className="w-4 h-4 text-accent-600 shrink-0 mt-0.5" />
              <span>
                {contentText(
                  settings,
                  'contact-notification-note',
                  'Compulsory updates are sent to both your Email and Mobile Number for every option you select.'
                )}
              </span>
            </div>

            {selectedPropertyObj && (
              <p className="text-sm font-medium text-accent-700 mb-4">
                {contentText(settings, 'contact-selected-property-prefix', 'Selected property:')} {selectedPropertyObj.title}
              </p>
            )}

            {successInfo && (
              <div role="status" className="bg-green-50 border border-green-400 text-green-800 px-4 py-3 rounded-lg mb-6 text-sm space-y-1">
                <div className="flex items-center gap-2 font-semibold">
                  <CheckCircle className="w-4 h-4 text-green-600" />
                  <span>{successInfo.message}</span>
                </div>
                <div className="text-xs text-green-700 space-y-0.5">
                  <div>
                    Email ({successInfo.email}): <strong>{successInfo.emailStatus}</strong>
                    {successInfo.emailError ? ` — ${successInfo.emailError}` : ''}
                  </div>
                  <div>
                    Mobile SMS ({successInfo.mobile}): <strong>{successInfo.smsStatus}</strong>
                    {successInfo.smsError ? ` — ${successInfo.smsError}` : ''}
                  </div>
                  {(successInfo.emailStatus === 'SIMULATED' || successInfo.smsStatus === 'SIMULATED') && (
                    <div className="text-amber-800 pt-1">
                      Saved in backend Notification Logs. Configure live SMTP/SMS environment variables on Render for external delivery.
                    </div>
                  )}
                </div>
              </div>
            )}
            {error && <div role="alert" className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-6 text-sm">{error}</div>}

            <form onSubmit={handleSubmit} className="space-y-4">
              <label className="block text-sm font-medium text-gray-700">
                {contentText(settings, 'contact-name-label', 'Full Name *')}
                <input
                  type="text"
                  name="full_name"
                  value={formData.full_name}
                  onChange={handleChange}
                  required
                  className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
                />
              </label>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <label className="block text-sm font-medium text-gray-700">
                  {contentText(settings, 'contact-email-label', 'Email *')}
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    required
                    placeholder="you@example.com"
                    className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
                  />
                </label>

                <label className="block text-sm font-medium text-gray-700">
                  {contentText(settings, 'contact-phone-label', 'Mobile Number *')}
                  <input
                    type="tel"
                    name="phone"
                    value={formData.phone}
                    onChange={handleChange}
                    required
                    placeholder="+1 (555) 123-4567"
                    className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
                  />
                </label>
              </div>

              <label className="block text-sm font-medium text-gray-700">
                {contentText(settings, 'contact-interest-label', "I'm interested in *")}
                <select
                  name="inquiry_type"
                  value={formData.inquiry_type}
                  onChange={handleChange}
                  required
                  className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent bg-white"
                >
                  {inquiryTypes.map((inquiryType) => (
                    <option key={inquiryType.code} value={inquiryType.code}>
                      {inquiryType.label}
                    </option>
                  ))}
                </select>
              </label>

              <label className="block text-sm font-medium text-gray-700">
                {contentText(settings, 'contact-property-label', 'Property (required for Booking a Property)')}
                <select
                  name="property"
                  value={formData.property}
                  onChange={handleChange}
                  required={formData.inquiry_type === 'BOOK_PROPERTY'}
                  className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent bg-white"
                >
                  <option value="">
                    {contentText(settings, 'contact-property-placeholder', 'Select a property (optional unless booking)')}
                  </option>
                  {properties.map((prop) => (
                    <option key={prop.id} value={prop.id}>
                      {prop.title} — {prop.city} (${Number(prop.price).toLocaleString()})
                    </option>
                  ))}
                </select>
              </label>

              <label className="block text-sm font-medium text-gray-700">
                {contentText(settings, 'contact-message-label', 'Message *')}
                <textarea
                  name="message"
                  value={formData.message}
                  onChange={handleChange}
                  required
                  rows={4}
                  className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
                />
              </label>

              <button
                type="submit"
                disabled={loading}
                className="w-full btn-primary flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <span>{contentText(settings, 'contact-sending-label', 'Sending...')}</span>
                ) : (
                  <>
                    <Send className="w-5 h-5" />
                    <span>{contentText(settings, 'contact-submit-label', 'Send Message')}</span>
                  </>
                )}
              </button>
            </form>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ContactSection;
