import React, { useEffect, useState } from 'react';
import { Home } from 'lucide-react';
import { getMediaUrl } from '../services/api';

const Navbar = ({ settings }) => {
  const [isScrolled, setIsScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => setIsScrolled(window.scrollY > 50);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const scrollToSection = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
  const darkText = isScrolled ? 'text-primary-700 hover:text-accent-600' : 'text-white hover:text-accent-300';

  return (
    <nav className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${isScrolled ? 'bg-white shadow-lg py-3' : 'bg-transparent py-6'}`}>
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between">
          <button type="button" className="flex items-center space-x-2 text-left" onClick={() => scrollToSection('hero')} aria-label="Go to home">
            {settings?.logo_image ? <img src={getMediaUrl(settings.logo_image)} alt="Company logo" className="w-9 h-9 object-contain" /> : <Home className={`w-8 h-8 ${isScrolled ? 'text-accent-600' : 'text-white'}`} />}
            <span className={`text-2xl font-bold ${isScrolled ? 'text-primary-900' : 'text-white'}`}>
              {settings?.company_name || 'Nelo Real Estates'}
            </span>
          </button>

          <div className="hidden md:flex items-center space-x-8">
            <button type="button" onClick={() => scrollToSection('properties')} className={`font-medium transition-colors ${darkText}`}>
              {settings?.nav_properties_label || 'Properties'}
            </button>
            <button type="button" onClick={() => scrollToSection('agents')} className={`font-medium transition-colors ${darkText}`}>
              {settings?.nav_agents_label || 'Agents'}
            </button>
            <button type="button" onClick={() => scrollToSection('testimonials')} className={`font-medium transition-colors ${darkText}`}>
              {settings?.nav_testimonials_label || 'Testimonials'}
            </button>
            <button type="button" onClick={() => scrollToSection('contact')} className={`font-medium transition-colors ${darkText}`}>
              {settings?.nav_contact_label || 'Contact'}
            </button>
            <button type="button" onClick={() => scrollToSection('contact')} className="btn-primary">
              {settings?.nav_cta_label || 'Book Consultation'}
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
