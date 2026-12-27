import React, { useState } from 'react';
import { Camera, CheckCircle, Globe2, Home, Link2, Play, X } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';
import { demoSiteSettings } from '../services/demoData';

const scrollToSection = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });

const Footer = ({
  settings,
  legalDocument,
  onOpenLegal,
  onCloseLegal,
  onFilterProperties,
  onSelectServiceInquiry,
}) => {
  const [activeService, setActiveService] = useState(null);
  const [logoError, setLogoError] = useState(false);

  const companyName = settings?.company_name || 'Nelo Real Estates';
  const servicesList = settings?.services?.length
    ? settings.services
    : (settings?.footer_services?.length
        ? settings.footer_services.map((title, idx) => ({
            id: idx + 1,
            title,
            description: `${title} provided by ${companyName} with dedicated advisor guidance and live email/SMS updates.`,
            highlights: ['Dedicated licensed advisor', 'Transparent market data', 'Email & Mobile SMS notifications'],
            action_type: title.toLowerCase().includes('sale')
              ? 'FILTER_SALE'
              : title.toLowerCase().includes('rental')
              ? 'FILTER_RENT'
              : 'MODAL',
            default_inquiry_type: title.toLowerCase().includes('rental') ? 'RENT' : 'BUY',
          }))
        : demoSiteSettings.services);

  const socialLinks = [
    { label: 'Facebook', url: settings?.facebook_url || 'https://www.facebook.com/', Icon: Globe2 },
    { label: 'Instagram', url: settings?.instagram_url || 'https://www.instagram.com/', Icon: Camera },
    { label: 'LinkedIn', url: settings?.linkedin_url || 'https://www.linkedin.com/', Icon: Link2 },
    { label: 'YouTube', url: settings?.youtube_url || 'https://www.youtube.com/', Icon: Play },
  ];

  const privacyLabel = contentText(settings, 'footer-privacy-label', 'Privacy Policy');
  const termsLabel = contentText(settings, 'footer-terms-label', 'Terms of Service');
  const cookieLabel = contentText(settings, 'footer-cookie-label', 'Cookie Policy');

  const legalContent = {
    'Privacy Policy': {
      title: privacyLabel,
      hash: '#privacy-policy',
      body: settings?.privacy_policy || demoSiteSettings.privacy_policy,
    },
    'Terms of Service': {
      title: termsLabel,
      hash: '#terms-of-service',
      body: settings?.terms_of_service || demoSiteSettings.terms_of_service,
    },
    'Cookie Policy': {
      title: cookieLabel,
      hash: '#cookie-policy',
      body: settings?.cookie_policy || demoSiteSettings.cookie_policy,
    },
  };

  const handleQuickLink = (event, id) => {
    event.preventDefault();
    if (id === 'properties') {
      onFilterProperties?.({});
    }
    scrollToSection(id);
  };

  const handleServiceClick = (service) => {
    setActiveService(service);
  };

  const handleLegalClick = (event, docKey) => {
    event.preventDefault();
    onOpenLegal?.(docKey);
  };

  const logoSrc = !logoError ? getMediaUrl(settings?.logo_image_url || settings?.logo_image, '/images/logo.svg') : '';
  const addressLine1 = settings?.office_address_line_1 || '123 Real Estate Avenue, Suite 100';
  const addressLine2 = settings?.office_address_line_2 || 'New York, NY 10001';
  const mapsUrl = `https://maps.google.com/?q=${encodeURIComponent(`${addressLine1}, ${addressLine2}`)}`;
  const contactPhone = settings?.contact_phone || '+1 (555) 123-4567';
  const contactEmail = settings?.contact_email || 'info@nelorealestates.com';

  return (
    <footer className="bg-primary-900 text-white pt-16 pb-24 lg:pb-10">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-12">
          <div>
            <a
              href="#hero"
              onClick={(e) => handleQuickLink(e, 'hero')}
              className="inline-flex items-center space-x-2 mb-4 text-left"
            >
              {logoSrc ? (
                <img
                  src={logoSrc}
                  alt={companyName}
                  onError={() => setLogoError(true)}
                  className="w-9 h-9 rounded-lg object-contain"
                />
              ) : (
                <Home className="w-8 h-8 text-accent-400" />
              )}
              <span className="text-2xl font-bold">{companyName}</span>
            </a>
            <p className="text-gray-400 mb-4">
              {settings?.footer_description ||
                'Your trusted partner in finding the perfect property. Making real estate dreams come true since 2008.'}
            </p>
            <div className="flex space-x-4">
              {socialLinks.map(({ label, url, Icon }) =>
                url ? (
                  <a
                    key={label}
                    href={url}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={label}
                    title={label}
                    className="text-gray-400 hover:text-accent-400 transition-colors"
                  >
                    <Icon className="w-5 h-5" />
                  </a>
                ) : null
              )}
            </div>
          </div>

          <div>
            <h3 className="text-lg font-semibold mb-4">
              {contentText(settings, 'footer-quick-links-title', 'Quick Links')}
            </h3>
            <ul className="space-y-2">
              {[
                ['properties', contentText(settings, 'footer-properties-link', 'Browse Properties')],
                ['agents', contentText(settings, 'footer-agents-link', 'Our Agents')],
                ['testimonials', contentText(settings, 'footer-testimonials-link', 'Testimonials')],
                ['contact', contentText(settings, 'footer-contact-link', 'Contact Us')],
              ].map(([id, label]) => (
                <li key={id}>
                  <a
                    href={`#${id}`}
                    onClick={(e) => handleQuickLink(e, id)}
                    className="text-gray-400 hover:text-accent-400 transition-colors inline-block"
                  >
                    {label}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h3 className="text-lg font-semibold mb-4">
              {contentText(settings, 'footer-services-title', 'Our Services')}
            </h3>
            <ul className="space-y-2">
              {servicesList.map((service) => (
                <li key={service.id || service.title}>
                  <button
                    type="button"
                    onClick={() => handleServiceClick(service)}
                    className="text-gray-400 hover:text-accent-400 transition-colors text-left"
                  >
                    {service.title}
                  </button>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h3 className="text-lg font-semibold mb-4">
              {contentText(settings, 'footer-contact-title', 'Contact Info')}
            </h3>
            <ul className="space-y-2 text-gray-400">
              <li>
                <a
                  href={mapsUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-accent-400 transition-colors block"
                >
                  <span className="block">{addressLine1}</span>
                  <span className="block">{addressLine2}</span>
                </a>
              </li>
              <li className="pt-2">
                <a className="hover:text-accent-400 transition-colors" href={`tel:${contactPhone}`}>
                  {contentText(settings, 'footer-phone-prefix', 'Phone:')} {contactPhone}
                </a>
              </li>
              <li>
                <a className="hover:text-accent-400 transition-colors" href={`mailto:${contactEmail}`}>
                  {contentText(settings, 'footer-email-prefix', 'Email:')} {contactEmail}
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-800 pt-8 lg:pr-24">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-gray-400 text-sm text-center md:text-left">
              &copy; {new Date().getFullYear()} {companyName}. {contentText(settings, 'footer-rights-text', 'All rights reserved.')}
            </p>
            <div className="flex flex-wrap justify-center gap-6 text-sm">
              {Object.entries(legalContent).map(([docKey, doc]) => (
                <a
                  key={docKey}
                  href={doc.hash}
                  onClick={(e) => handleLegalClick(e, docKey)}
                  className="text-gray-400 hover:text-accent-400 transition-colors"
                >
                  {doc.title}
                </a>
              ))}
            </div>
          </div>
        </div>
      </div>

      {activeService && (
        <div
          className="fixed inset-0 z-[60] bg-black/60 flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-label={activeService.title}
          onClick={() => setActiveService(null)}
        >
          <div
            className="bg-white text-gray-800 max-w-lg w-full rounded-2xl p-6 shadow-2xl space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex justify-between items-center gap-4 border-b border-gray-100 pb-3">
              <h2 className="text-2xl font-bold text-primary-900">{activeService.title}</h2>
              <button
                type="button"
                onClick={() => setActiveService(null)}
                aria-label="Close service details"
                className="p-1.5 rounded-full hover:bg-gray-100"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <p className="text-gray-700 leading-relaxed">{activeService.description}</p>
            {Array.isArray(activeService.highlights) && activeService.highlights.length > 0 && (
              <ul className="space-y-2 bg-gray-50 rounded-xl p-4">
                {activeService.highlights.map((item) => (
                  <li key={item} className="flex items-start gap-2 text-sm text-primary-800">
                    <CheckCircle className="w-4 h-4 text-accent-600 shrink-0 mt-0.5" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            )}
            <div className="flex flex-wrap gap-3 pt-2">
              {(activeService.action_type === 'FILTER_SALE' || activeService.action_type === 'FILTER_RENT') && (
                <button
                  type="button"
                  onClick={() => {
                    const statusFilter = activeService.action_type === 'FILTER_SALE' ? 'FOR_SALE' : 'FOR_RENT';
                    onFilterProperties?.({ status: statusFilter });
                    setActiveService(null);
                    scrollToSection('properties');
                  }}
                  className="flex-1 btn-secondary text-sm py-2.5"
                >
                  {activeService.action_type === 'FILTER_SALE' ? 'Browse Properties For Sale' : 'Browse Rental Properties'}
                </button>
              )}
              <button
                type="button"
                onClick={() => {
                  onSelectServiceInquiry?.(activeService);
                  setActiveService(null);
                  scrollToSection('contact');
                }}
                className="flex-1 btn-primary text-sm py-2.5"
              >
                Inquire About {activeService.title}
              </button>
            </div>
          </div>
        </div>
      )}

      {legalDocument && legalContent[legalDocument] && (
        <div
          className="fixed inset-0 z-[60] bg-black/60 flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-label={legalContent[legalDocument].title}
          onClick={onCloseLegal}
        >
          <div
            className="bg-white text-gray-800 max-w-2xl w-full max-h-[85vh] overflow-y-auto rounded-2xl p-6 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex justify-between items-center gap-4 mb-4 pb-3 border-b border-gray-200 sticky top-0 bg-white">
              <h2 className="text-2xl font-bold text-primary-900">{legalContent[legalDocument].title}</h2>
              <button
                type="button"
                onClick={onCloseLegal}
                aria-label="Close legal policy"
                className="p-1.5 rounded-full hover:bg-gray-100"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="whitespace-pre-line leading-relaxed text-sm text-gray-700">
              {legalContent[legalDocument].body}
            </div>
          </div>
        </div>
      )}
    </footer>
  );
};

export default Footer;
