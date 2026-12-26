import React, { useState } from 'react';
import { Bot, LoaderCircle, MessageCircle, Search, Send, X } from 'lucide-react';
import { createInquiry, getProperties } from '../services/api';
import { contentText } from '../services/content';

const PropertyAssistant = ({ settings }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [properties, setProperties] = useState([]);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [booking, setBooking] = useState({ full_name: '', email: '', phone: '', message: '' });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  const budgetFromQuery = (value) => {
    const match = value.toLowerCase().replace(/,/g, '').match(/(?:\$|under\s+|below\s+|budget\s+(?:of\s+)?)(\d+(?:\.\d+)?)\s*(m|million|k|thousand)?/);
    if (!match) return null;

    const amount = Number(match[1]);
    const unit = match[2];
    if (!Number.isFinite(amount)) return null;
    if (unit === 'm' || unit === 'million') return amount * 1_000_000;
    if (unit === 'k' || unit === 'thousand') return amount * 1_000;
    return amount;
  };

  const searchProperties = async (event) => {
    event.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setMessage('');
    try {
      const budget = budgetFromQuery(query.trim());
      const data = await getProperties(budget ? { max_price: budget } : { search: query.trim() });
      const matches = data.results || data;
      setProperties(matches);
      setMessage(matches.length ? 'Here are matching properties. Select one to make a booking request.' : 'No exact matches yet. Try a city, property type, or a shorter search.');
    } catch {
      setMessage('I could not search properties right now. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const submitBooking = async (event) => {
    event.preventDefault();
    if (!selectedProperty) return;
    setLoading(true);
    setMessage('');
    try {
      const response = await createInquiry({
        ...booking,
        inquiry_type: 'BOOK_PROPERTY',
        property: selectedProperty.id,
        message: booking.message || `Booking request for ${selectedProperty.title}.`,
      });
      setMessage(response.message || 'Your booking request has been received.');
      setSelectedProperty(null);
      setBooking({ full_name: '', email: '', phone: '', message: '' });
    } catch (error) {
      const details = error.response?.data;
      setMessage(typeof details?.detail === 'string' ? details.detail : 'Your booking request could not be submitted. Please check the details and try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed bottom-5 left-5 z-50">
      {isOpen && <div className="mb-3 w-[min(24rem,calc(100vw-2.5rem))] max-h-[75vh] overflow-y-auto rounded-2xl bg-white shadow-2xl border border-gray-200">
        <div className="sticky top-0 flex items-center justify-between gap-3 bg-primary-900 text-white p-4"><div className="flex items-center gap-2"><Bot className="w-5 h-5 text-accent-400" /><h2 className="font-bold">{settings?.assistant_title || 'Nelo AI Property Assistant'}</h2></div><button type="button" onClick={() => setIsOpen(false)} aria-label="Close assistant"><X className="w-5 h-5" /></button></div>
        <div className="p-4 space-y-4"><p className="text-sm text-gray-700">{settings?.assistant_welcome_text || 'Tell me a city, property type, or budget and I will help you find a property or make a booking request.'}</p>
          <form onSubmit={searchProperties} className="flex gap-2"><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={contentText(settings, 'assistant-search-placeholder', 'Search city or property type')} className="min-w-0 flex-1 px-3 py-2 border rounded-lg focus:ring-2 focus:ring-accent-500" /><button type="submit" disabled={loading} aria-label="Search properties" className="btn-primary px-3"><Search className="w-5 h-5" /></button></form>
          {loading && <div className="flex items-center gap-2 text-sm text-gray-600"><LoaderCircle className="w-4 h-4 animate-spin" /> Working…</div>}
          {message && <p role="status" className="rounded-lg bg-primary-50 p-3 text-sm text-primary-800">{message}</p>}
          {!selectedProperty && properties.length > 0 && <div className="space-y-2">{properties.map((property) => <button type="button" key={property.id} onClick={() => setSelectedProperty(property)} className="w-full text-left p-3 border rounded-lg hover:border-accent-500 hover:bg-accent-50"><span className="font-semibold block">{property.title}</span><span className="text-sm text-gray-600">{property.city} · ${Number(property.price).toLocaleString()}</span></button>)}</div>}
          {selectedProperty && <form onSubmit={submitBooking} className="space-y-3 border-t pt-4"><div><p className="font-semibold">Book: {selectedProperty.title}</p><button type="button" className="text-sm text-accent-700 underline" onClick={() => setSelectedProperty(null)}>Choose another property</button></div><input required placeholder="Your name" value={booking.full_name} onChange={(event) => setBooking({ ...booking, full_name: event.target.value })} className="w-full px-3 py-2 border rounded-lg" /><input required type="email" placeholder="Email" value={booking.email} onChange={(event) => setBooking({ ...booking, email: event.target.value })} className="w-full px-3 py-2 border rounded-lg" /><input required type="tel" placeholder="Phone" value={booking.phone} onChange={(event) => setBooking({ ...booking, phone: event.target.value })} className="w-full px-3 py-2 border rounded-lg" /><textarea placeholder="Message (optional)" value={booking.message} onChange={(event) => setBooking({ ...booking, message: event.target.value })} rows="3" className="w-full px-3 py-2 border rounded-lg" /><button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2"><Send className="w-4 h-4" /> {contentText(settings, 'assistant-send-booking', 'Send booking request')}</button></form>}
        </div>
      </div>}
      <button type="button" onClick={() => setIsOpen(!isOpen)} aria-expanded={isOpen} aria-label="Open AI property assistant" className="w-14 h-14 rounded-full bg-primary-900 text-white shadow-xl hover:bg-primary-800 transition-colors flex items-center justify-center"><MessageCircle className="w-7 h-7" /></button>
    </div>
  );
};

export default PropertyAssistant;
