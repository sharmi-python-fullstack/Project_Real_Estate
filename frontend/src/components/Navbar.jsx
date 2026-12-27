import React, { useEffect, useState } from 'react';
import { Home, Menu, User, X } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const Navbar = ({ settings, currentUser, onOpenAuth }) => {
  const [isScrolled, setIsScrolled] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [logoError, setLogoError] = useState(false);

  useEffect(() => {
    const handleScroll = () => setIsScrolled(window.scrollY > 50);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const scrollToSection = (id) => {
    setMobileMenuOpen(false);
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
  };

  const darkText = isScrolled ? 'text-primary-700 hover:text-accent-600' : 'text-white hover:text-accent-300';
  const logoSrc = !logoError ? getMediaUrl(settings?.logo_image_url || settings?.logo_image, '/images/logo.svg') : '';

  return (
    <nav className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${isScrolled || mobileMenuOpen ? 'bg-white shadow-lg py-3' : 'bg-transparent py-5'}`}>
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between gap-4">
          <button
            type="button"
            className="flex items-center space-x-2.5 text-left"
            onClick={() => scrollToSection('hero')}
            aria-label="Go to home"
          >
            {logoSrc ? (
              <img
                src={logoSrc}
                alt={settings?.company_name || 'Nelo Real Estates'}
                onError={() => setLogoError(true)}
                className="w-9 h-9 rounded-lg object-contain"
              />
            ) : (
              <Home className={`w-8 h-8 ${isScrolled || mobileMenuOpen ? 'text-accent-600' : 'text-white'}`} />
            )}
            <span className={`text-xl md:text-2xl font-bold ${isScrolled || mobileMenuOpen ? 'text-primary-900' : 'text-white'}`}>
              {settings?.company_name || 'Nelo Real Estates'}
            </span>
          </button>

          <div className="hidden lg:flex items-center space-x-6">
            <button type="button" onClick={() => scrollToSection('properties')} className={`font-medium transition-colors ${isScrolled ? 'text-primary-700 hover:text-accent-600' : darkText}`}>
              {settings?.nav_properties_label || 'Properties'}
            </button>
            <button type="button" onClick={() => scrollToSection('agents')} className={`font-medium transition-colors ${isScrolled ? 'text-primary-700 hover:text-accent-600' : darkText}`}>
              {settings?.nav_agents_label || 'Agents'}
            </button>
            <button type="button" onClick={() => scrollToSection('testimonials')} className={`font-medium transition-colors ${isScrolled ? 'text-primary-700 hover:text-accent-600' : darkText}`}>
              {settings?.nav_testimonials_label || 'Testimonials'}
            </button>
            <button type="button" onClick={() => scrollToSection('contact')} className={`font-medium transition-colors ${isScrolled ? 'text-primary-700 hover:text-accent-600' : darkText}`}>
              {settings?.nav_contact_label || 'Contact'}
            </button>

            {currentUser ? (
              <button
                type="button"
                onClick={() => onOpenAuth('account')}
                className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg font-medium border transition-colors ${
                  isScrolled
                    ? 'border-primary-200 text-primary-800 hover:bg-primary-50'
                    : 'border-white/40 text-white hover:bg-white/10'
                }`}
              >
                <User className="w-4 h-4" />
                <span>{contentText(settings, 'nav-account-label', 'My Updates')}</span>
              </button>
            ) : (
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => onOpenAuth('login')}
                  className={`font-medium px-3 py-2 rounded-lg transition-colors ${isScrolled ? 'text-primary-700 hover:bg-primary-50' : 'text-white hover:bg-white/10'}`}
                >
                  {contentText(settings, 'nav-login-label', 'Sign In')}
                </button>
                <button
                  type="button"
                  onClick={() => onOpenAuth('register')}
                  className={`font-medium px-3 py-2 rounded-lg border transition-colors ${isScrolled ? 'border-accent-600 text-accent-700 hover:bg-accent-50' : 'border-white/40 text-white hover:bg-white/10'}`}
                >
                  {contentText(settings, 'nav-register-label', 'Register')}
                </button>
              </div>
            )}

            <button type="button" onClick={() => scrollToSection('contact')} className="btn-primary">
              {settings?.nav_cta_label || 'Book Consultation'}
            </button>
          </div>

          <button
            type="button"
            onClick={() => setMobileMenuOpen((prev) => !prev)}
            aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            className={`lg:hidden p-2 rounded-lg ${isScrolled || mobileMenuOpen ? 'text-primary-900' : 'text-white'}`}
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {mobileMenuOpen && (
          <div className="lg:hidden mt-4 pb-4 border-t border-gray-200 pt-4 flex flex-col space-y-3">
            <button type="button" onClick={() => scrollToSection('properties')} className="text-left font-medium text-primary-800 hover:text-accent-600 py-1">
              {settings?.nav_properties_label || 'Properties'}
            </button>
            <button type="button" onClick={() => scrollToSection('agents')} className="text-left font-medium text-primary-800 hover:text-accent-600 py-1">
              {settings?.nav_agents_label || 'Agents'}
            </button>
            <button type="button" onClick={() => scrollToSection('testimonials')} className="text-left font-medium text-primary-800 hover:text-accent-600 py-1">
              {settings?.nav_testimonials_label || 'Testimonials'}
            </button>
            <button type="button" onClick={() => scrollToSection('contact')} className="text-left font-medium text-primary-800 hover:text-accent-600 py-1">
              {settings?.nav_contact_label || 'Contact'}
            </button>
            <div className="flex flex-wrap gap-2 pt-2">
              {currentUser ? (
                <button
                  type="button"
                  onClick={() => { setMobileMenuOpen(false); onOpenAuth('account'); }}
                  className="btn-secondary text-sm py-2 px-4"
                >
                  {contentText(settings, 'nav-account-label', 'My Updates')}
                </button>
              ) : (
                <>
                  <button
                    type="button"
                    onClick={() => { setMobileMenuOpen(false); onOpenAuth('login'); }}
                    className="btn-secondary text-sm py-2 px-4"
                  >
                    {contentText(settings, 'nav-login-label', 'Sign In')}
                  </button>
                  <button
                    type="button"
                    onClick={() => { setMobileMenuOpen(false); onOpenAuth('register'); }}
                    className="px-4 py-2 border border-accent-600 text-accent-700 rounded-lg font-semibold text-sm"
                  >
                    {contentText(settings, 'nav-register-label', 'Register')}
                  </button>
                </>
              )}
              <button type="button" onClick={() => scrollToSection('contact')} className="btn-primary text-sm py-2 px-4">
                {settings?.nav_cta_label || 'Book Consultation'}
              </button>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
};

export default Navbar;
