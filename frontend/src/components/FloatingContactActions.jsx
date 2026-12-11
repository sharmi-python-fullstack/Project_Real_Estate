import React from 'react';
import { MessageCircle, Phone } from 'lucide-react';

const FloatingContactActions = ({ settings }) => {
  const phone = settings?.contact_phone || '+1 (555) 123-4567';
  const whatsappNumber = (settings?.whatsapp_number || '').replace(/\D/g, '');

  return (
    <div className="fixed right-5 bottom-5 z-40 flex flex-col gap-3">
      {whatsappNumber && <a href={`https://wa.me/${whatsappNumber}`} target="_blank" rel="noreferrer" aria-label="Contact us on WhatsApp" title="WhatsApp" className="w-14 h-14 rounded-full bg-green-500 text-white shadow-xl hover:bg-green-600 transition-colors flex items-center justify-center"><MessageCircle className="w-7 h-7" /></a>}
      <a href={`tel:${phone}`} aria-label={`Call ${phone}`} title={`Call ${phone}`} className="w-14 h-14 rounded-full bg-accent-600 text-white shadow-xl hover:bg-accent-700 transition-colors flex items-center justify-center"><Phone className="w-6 h-6" /></a>
    </div>
  );
};

export default FloatingContactActions;
