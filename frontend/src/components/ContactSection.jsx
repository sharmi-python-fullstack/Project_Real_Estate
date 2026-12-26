import React, { useEffect, useState } from 'react';
import { Mail, MapPin, Phone, Send } from 'lucide-react';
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

const ContactSection = ({ prefilledProperty = null, settings }) => {
  const [formData, setFormData] = useState(emptyForm);
  const [loading, setLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (!prefilledProperty) return;
    setFormData((current) => ({
      ...current,
      inquiry_type: 'SCHEDULE_TOUR',
      property: prefilledProperty.id,
      message: `I would like to schedule a tour for ${prefilledProperty.title}.`,
    }));
  }, [prefilledProperty]);

  const handleChange = (event) => setFormData({ ...formData, [event.target.name]: event.target.value });

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');
    setSuccessMessage('');
    try {
      const response = await createInquiry({ ...formData, property: formData.property || null });
      setSuccessMessage(response.message || 'Thank you! We have received your inquiry.');
      setFormData(emptyForm);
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
                <div><h4 className="font-semibold text-primary-900 mb-1">{settings?.office_label || 'Our Office'}</h4><p className="text-gray-600">{settings?.office_address_line_1 || '123 Real Estate Avenue, Suite 100'}</p><p className="text-gray-600">{settings?.office_address_line_2 || 'New York, NY 10001'}</p></div>
              </div>
              <div className="flex items-start space-x-4">
                <div className="bg-accent-100 p-3 rounded-lg"><Phone className="w-6 h-6 text-accent-600" /></div>
                <div><h4 className="font-semibold text-primary-900 mb-1">{settings?.phone_label || 'Phone'}</h4><a href={`tel:${phone}`} className="text-gray-600 hover:text-accent-600">{phone}</a><p className="text-gray-600">{settings?.office_hours || 'Mon-Fri 9am-6pm'}</p></div>
              </div>
              <div className="flex items-start space-x-4">
                <div className="bg-accent-100 p-3 rounded-lg"><Mail className="w-6 h-6 text-accent-600" /></div>
                <div><h4 className="font-semibold text-primary-900 mb-1">{settings?.email_label || 'Email'}</h4><a href={`mailto:${email}`} className="text-gray-600 hover:text-accent-600">{email}</a><p className="text-gray-600">{settings?.email_response_text || 'We reply within 24 hours'}</p></div>
              </div>
            </div>

            <div className="bg-gradient-to-br from-primary-600 to-primary-800 rounded-xl p-8 text-white">
              <h3 className="text-2xl font-bold mb-4">{settings?.why_choose_us_title || 'Why Choose Us?'}</h3>
              <ul className="space-y-3">{whyChooseUsPoints.map((point) => <li key={point} className="flex items-center"><span className="w-2 h-2 bg-accent-400 rounded-full mr-3" />{point}</li>)}</ul>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-8">
            <h3 className="text-2xl font-bold text-primary-900 mb-2">{settings?.contact_form_title || 'Send Us a Message'}</h3>
            {prefilledProperty && <p className="text-sm text-accent-700 mb-4">Tour request for: {prefilledProperty.title}</p>}
            {successMessage && <div role="status" className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded-lg mb-6">{successMessage}</div>}
            {error && <div role="alert" className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-6">{error}</div>}

            <form onSubmit={handleSubmit} className="space-y-4">
              <label className="block text-sm font-medium text-gray-700">{contentText(settings, 'contact-name-label', 'Full Name *')}<input type="text" name="full_name" value={formData.full_name} onChange={handleChange} required className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent" /></label>
              <label className="block text-sm font-medium text-gray-700">{contentText(settings, 'contact-email-label', 'Email *')}<input type="email" name="email" value={formData.email} onChange={handleChange} required className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent" /></label>
              <label className="block text-sm font-medium text-gray-700">{contentText(settings, 'contact-phone-label', 'Phone *')}<input type="tel" name="phone" value={formData.phone} onChange={handleChange} required className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent" /></label>
              <label className="block text-sm font-medium text-gray-700">{contentText(settings, 'contact-interest-label', "I'm interested in *")}
                <select name="inquiry_type" value={formData.inquiry_type} onChange={handleChange} required disabled={Boolean(prefilledProperty)} className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent disabled:bg-gray-100">
                  {inquiryTypes.map((inquiryType) => <option key={inquiryType.code} value={inquiryType.code}>{inquiryType.label}</option>)}
                </select>
              </label>
              <label className="block text-sm font-medium text-gray-700">{contentText(settings, 'contact-message-label', 'Message *')}<textarea name="message" value={formData.message} onChange={handleChange} required rows={5} className="mt-2 w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent" /></label>
              <button type="submit" disabled={loading} className="w-full btn-primary flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed">{loading ? <span>Sending...</span> : <><Send className="w-5 h-5" /><span>{contentText(settings, 'contact-submit-label', 'Send Message')}</span></>}</button>
            </form>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ContactSection;
