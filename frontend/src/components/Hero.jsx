import React, { useState } from 'react';
import { RotateCcw, Search } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const emptyFilters = { status: '', city: '', property_type: '', max_price: '' };

const Hero = ({ onSearch, settings }) => {
  const [filters, setFilters] = useState(emptyFilters);

  const handleSearch = (event) => {
    event.preventDefault();
    onSearch(Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== '')));
    document.getElementById('properties')?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleReset = () => {
    setFilters(emptyFilters);
    onSearch({});
  };

  const hasFilters = Object.values(filters).some((value) => value !== '');
  const heroImage = getMediaUrl(settings?.hero_image_url, '/images/hero.jpg');

  return (
    <div id="hero" className="relative h-screen min-h-[680px] flex items-center justify-center">
      <div className="absolute inset-0 bg-cover bg-center" style={{ backgroundImage: `url(${heroImage}), url('/images/hero.jpg')` }}>
        <div className="absolute inset-0 bg-gradient-to-b from-primary-900/80 via-primary-900/70 to-primary-900/90" />
      </div>

      <div className="relative z-10 container mx-auto px-4 text-center">
        <h1 className="text-4xl sm:text-5xl md:text-7xl font-bold text-white mb-6">
          {settings?.hero_title || 'Find Your Dream Home'}
        </h1>
        <p className="text-lg md:text-2xl text-gray-200 mb-10 max-w-3xl mx-auto">
          {settings?.hero_subtitle || 'Discover exceptional properties in the most desirable neighborhoods. Your perfect home awaits.'}
        </p>

        <div className="max-w-5xl mx-auto bg-white rounded-2xl shadow-2xl p-6">
          <form onSubmit={handleSearch} className="grid grid-cols-1 md:grid-cols-5 gap-4">
            <select
              aria-label="Property status"
              value={filters.status}
              onChange={(event) => setFilters({ ...filters, status: event.target.value })}
              className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
            >
              <option value="">{contentText(settings, 'hero-status-placeholder', 'Status')}</option>
              <option value="FOR_SALE">{contentText(settings, 'hero-status-for-sale', 'For Sale')}</option>
              <option value="FOR_RENT">{contentText(settings, 'hero-status-for-rent', 'For Rent')}</option>
              <option value="SOLD">{contentText(settings, 'hero-status-sold', 'Sold')}</option>
            </select>
            <input
              type="text"
              aria-label="City"
              placeholder={contentText(settings, 'hero-city-placeholder', 'City')}
              value={filters.city}
              onChange={(event) => setFilters({ ...filters, city: event.target.value })}
              className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
            />
            <select
              aria-label="Property type"
              value={filters.property_type}
              onChange={(event) => setFilters({ ...filters, property_type: event.target.value })}
              className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
            >
              <option value="">{contentText(settings, 'hero-property-type-placeholder', 'Property Type')}</option>
              <option value="APARTMENT">{contentText(settings, 'hero-type-apartment', 'Apartment')}</option>
              <option value="VILLA">{contentText(settings, 'hero-type-villa', 'Villa')}</option>
              <option value="HOUSE">{contentText(settings, 'hero-type-house', 'House')}</option>
              <option value="COMMERCIAL">{contentText(settings, 'hero-type-commercial', 'Commercial')}</option>
            </select>
            <input
              type="number"
              min="0"
              aria-label="Maximum price"
              placeholder={contentText(settings, 'hero-max-price-placeholder', 'Max Price')}
              value={filters.max_price}
              onChange={(event) => setFilters({ ...filters, max_price: event.target.value })}
              className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-500 focus:border-transparent"
            />
            <div className="flex gap-2">
              <button type="submit" className="flex-1 btn-primary flex items-center justify-center space-x-2">
                <Search className="w-5 h-5" />
                <span>{settings?.hero_search_button_label || 'Search'}</span>
              </button>
              {hasFilters && (
                <button
                  type="button"
                  onClick={handleReset}
                  title={contentText(settings, 'hero-reset-label', 'Show All')}
                  aria-label={contentText(settings, 'hero-reset-label', 'Show All')}
                  className="px-3 py-3 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-100"
                >
                  <RotateCcw className="w-5 h-5" />
                </button>
              )}
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Hero;
