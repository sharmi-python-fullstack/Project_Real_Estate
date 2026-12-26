import React, { useState } from 'react';
import { Camera, Globe2, Home, Link2, Play, X } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const scrollToSection = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });

const Footer = ({ settings }) => {
  const [legalDocument, setLegalDocument] = useState(null);
  const companyName = settings?.company_name || 'Nelo Real Estates';
  const services = settings?.footer_services?.length
    ? settings.footer_services
    : ['Property Sales', 'Property Rentals', 'Property Management', 'Real Estate Consultation', 'Market Analysis'];
  const socialLinks = [
    { label: 'Facebook', url: settings?.facebook_url || 'https://www.facebook.com/', Icon: Globe2 },
    { label: 'Instagram', url: settings?.instagram_url || 'https://www.instagram.com/', Icon: Camera },
    { label: 'LinkedIn', url: settings?.linkedin_url || 'https://www.linkedin.com/', Icon: Link2 },
    { label: 'YouTube', url: settings?.youtube_url || 'https://www.youtube.com/', Icon: Play },
  ];

  const legalContent = {
    'Privacy Policy': settings?.privacy_policy || 'Contact us for our privacy policy.',
    'Terms of Service': settings?.terms_of_service || 'Contact us for our terms of service.',
    'Cookie Policy': settings?.cookie_policy || 'This site uses only essential cookies.',
  };

  return (
    <footer className="bg-primary-900 text-white pt-16 pb-8">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-12">
          <div>
            <button type="button" onClick={() => scrollToSection('hero')} className="flex items-center space-x-2 mb-4 text-left">{settings?.logo_image ? <img src={getMediaUrl(settings.logo_image)} alt="Company logo" className="w-9 h-9 object-contain" /> : <Home className="w-8 h-8 text-accent-400" />}<span className="text-2xl font-bold">{companyName}</span></button>
            <p className="text-gray-400 mb-4">{settings?.footer_description || 'Your trusted partner in finding the perfect property. Making real estate dreams come true since 2008.'}</p>
            <div className="flex space-x-4">
              {socialLinks.map(({ label, url, Icon }) => url && <a key={label} href={url} target="_blank" rel="noreferrer" aria-label={label} className="text-gray-400 hover:text-accent-400 transition-colors"><Icon className="w-5 h-5" /></a>)}
            </div>
          </div>

          <div><h3 className="text-lg font-semibold mb-4">{contentText(settings, 'footer-quick-links-title', 'Quick Links')}</h3><ul className="space-y-2">
            {[
              ['properties', contentText(settings, 'footer-properties-link', 'Browse Properties')],
              ['agents', contentText(settings, 'footer-agents-link', 'Our Agents')],
              ['testimonials', contentText(settings, 'footer-testimonials-link', 'Testimonials')],
              ['contact', contentText(settings, 'footer-contact-link', 'Contact Us')],
            ].map(([id, label]) => <li key={id}><button type="button" onClick={() => scrollToSection(id)} className="text-gray-400 hover:text-accent-400 transition-colors">{label}</button></li>)}
          </ul></div>

          <div><h3 className="text-lg font-semibold mb-4">{contentText(settings, 'footer-services-title', 'Our Services')}</h3><ul className="space-y-2 text-gray-400">{services.map((service) => <li key={service}>{service}</li>)}</ul></div>

          <div><h3 className="text-lg font-semibold mb-4">{contentText(settings, 'footer-contact-title', 'Contact Info')}</h3><ul className="space-y-2 text-gray-400"><li>{settings?.office_address_line_1 || '123 Real Estate Avenue, Suite 100'}</li><li>{settings?.office_address_line_2 || 'New York, NY 10001'}</li><li className="pt-2"><a className="hover:text-accent-400" href={`tel:${settings?.contact_phone || '+1 (555) 123-4567'}`}>Phone: {settings?.contact_phone || '+1 (555) 123-4567'}</a></li><li><a className="hover:text-accent-400" href={`mailto:${settings?.contact_email || 'info@nelorealestates.com'}`}>Email: {settings?.contact_email || 'info@nelorealestates.com'}</a></li></ul></div>
        </div>

        <div className="border-t border-gray-800 pt-8"><div className="flex flex-col md:flex-row justify-between items-center"><p className="text-gray-400 text-sm mb-4 md:mb-0">&copy; {new Date().getFullYear()} {companyName}. All rights reserved.</p><div className="flex space-x-6 text-sm">{Object.keys(legalContent).map((title) => <button key={title} type="button" onClick={() => setLegalDocument(title)} className="text-gray-400 hover:text-accent-400 transition-colors">{title}</button>)}</div></div></div>
      </div>

      {legalDocument && <div className="fixed inset-0 z-[60] bg-black/60 flex items-center justify-center p-4" role="dialog" aria-modal="true" aria-label={legalDocument}><div className="bg-white text-gray-800 max-w-xl w-full rounded-xl p-6 shadow-2xl"><div className="flex justify-between items-center gap-4 mb-4"><h2 className="text-2xl font-bold text-primary-900">{legalDocument}</h2><button type="button" onClick={() => setLegalDocument(null)} aria-label="Close"><X /></button></div><p className="whitespace-pre-line leading-relaxed">{legalContent[legalDocument]}</p></div></div>}
    </footer>
  );
};

export default Footer;
