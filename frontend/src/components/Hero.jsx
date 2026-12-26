import React, { useState } from 'react';
import { Search } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const Hero = ({ onSearch, settings }) => {
  const [filters, setFilters] = useState({ status: '', city: '', property_type: '', max_price: '' });

  const handleSearch = (event) => {
    event.preventDefault();
    onSearch(Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== '')));
    document.getElementById('properties')?.scrollIntoView({ behavior: 'smooth' });
  };

  const heroImage = getMediaUrl(settings?.hero_image_url) || 'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=2075&q=80';

  return (
    <div id="hero" className="relative h-screen min-h-[680px] flex items-center justify-center">
      <div className="absolute inset-0 bg-cover bg-center" style={{ backgroundImage: `url(${heroImage})` }}>
        <div className="absolute inset-0 bg-gradient-to-b from-primary-900/80 via-primary-900/70 to-primary-900/90" />
      </div>

      <div className="relative z-10 container mx-auto px-4 text-center">
        <h1 className="text-5xl md:text-7xl font-bold text-white mb-6">
          {settings?.hero_title || 'Find Your Dream Home'}
        </h1>
        <p className="text-xl md:text-2xl text-gray-200 mb-12 max-w-3xl mx-auto">
          {settings?.hero_subtitle || 'Discover exceptional properties in the most desirable neighborhoods. Your perfect home awaits.'}
        </p>

        <div className="max-w-5xl mx-auto bg-white rounded-2xl shadow-2xl p-6">
          <form onSubmit={handleSearch} className="grid grid-cols-1 md:grid-cols-5 gap-4">
            <select value={filters.status} onChange={(event) => setFilters({ ...filters, status: event.target.value })} className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent">
              <option value="">{contentText(settings, 'hero-status-placeholder', 'Status')}</option>
              <option value="FOR_SALE">For Sale</option>
              <option value="FOR_RENT">For Rent</option>
            </select>
            <input type="text" placeholder={contentText(settings, 'hero-city-placeholder', 'City')} value={filters.city} onChange={(event) => setFilters({ ...filters, city: event.target.value })} className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent" />
            <select value={filters.property_type} onChange={(event) => setFilters({ ...filters, property_type: event.target.value })} className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent">
              <option value="">{contentText(settings, 'hero-property-type-placeholder', 'Property Type')}</option>
              <option value="APARTMENT">Apartment</option>
              <option value="VILLA">Villa</option>
              <option value="HOUSE">House</option>
              <option value="COMMERCIAL">Commercial</option>
            </select>
            <input type="number" min="0" placeholder={contentText(settings, 'hero-max-price-placeholder', 'Max Price')} value={filters.max_price} onChange={(event) => setFilters({ ...filters, max_price: event.target.value })} className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent" />
            <button type="submit" className="btn-primary flex items-center justify-center space-x-2">
              <Search className="w-5 h-5" />
              <span>{settings?.hero_search_button_label || 'Search'}</span>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Hero;
