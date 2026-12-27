import React from 'react';
import { Bed, Bath, Square, MapPin } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const PropertyGrid = ({ properties, onPropertyClick, onResetFilters, hasActiveFilter, settings }) => {
  if (!properties || properties.length === 0) {
    return (
      <div className="text-center py-12 space-y-4">
        <p className="text-xl text-gray-600">
          {contentText(settings, 'properties-empty', 'No properties found matching your criteria.')}
        </p>
        {hasActiveFilter && onResetFilters && (
          <button type="button" onClick={onResetFilters} className="btn-primary">
            {contentText(settings, 'properties-show-all-label', 'Show All Properties')}
          </button>
        )}
      </div>
    );
  }

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
    }).format(price);
  };

  const getStatusBadgeColor = (status) => {
    switch (status) {
      case 'FOR_SALE':
        return 'bg-green-500';
      case 'FOR_RENT':
        return 'bg-blue-500';
      case 'SOLD':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getStatusLabel = (status) => {
    if (status === 'FOR_SALE') return contentText(settings, 'property-status-for-sale', 'For Sale');
    if (status === 'FOR_RENT') return contentText(settings, 'property-status-for-rent', 'For Rent');
    if (status === 'SOLD') return contentText(settings, 'property-status-sold', 'Sold');
    return status.replace('_', ' ');
  };

  const sqftUnit = contentText(settings, 'property-sqft-unit', 'sqft');

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
      {properties.map((property) => {
        const imageSrc = getMediaUrl(property.cover_image || property.cover_image_url);
        return (
          <div
            key={property.id}
            className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-2xl transition-shadow duration-300 cursor-pointer flex flex-col"
            onClick={() => onPropertyClick(property.slug)}
          >
            <div className="relative h-64 overflow-hidden bg-gradient-to-br from-primary-600 to-primary-800">
              {imageSrc ? (
                <img
                  src={imageSrc}
                  alt={property.title}
                  className="w-full h-full object-cover hover:scale-110 transition-transform duration-300"
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center">
                  <span className="text-white text-4xl font-bold">{property.title[0]}</span>
                </div>
              )}

              <div className={`absolute top-4 left-4 ${getStatusBadgeColor(property.status)} text-white px-4 py-1.5 rounded-full text-sm font-semibold shadow`}>
                {getStatusLabel(property.status)}
              </div>

              {property.is_featured && (
                <div className="absolute top-4 right-4 bg-accent-500 text-white px-4 py-1.5 rounded-full text-sm font-semibold shadow">
                  {contentText(settings, 'property-featured', 'Featured')}
                </div>
              )}
            </div>

            <div className="p-6 flex-1 flex flex-col justify-between">
              <div>
                <div className="text-2xl font-bold text-accent-600 mb-2">
                  {formatPrice(property.price)}
                </div>
                <h3 className="text-xl font-semibold text-primary-900 mb-2 line-clamp-1">
                  {property.title}
                </h3>
                <div className="flex items-center text-gray-600 mb-4">
                  <MapPin className="w-4 h-4 mr-1 shrink-0" />
                  <span className="text-sm line-clamp-1">{property.address}</span>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between pt-4 border-t border-gray-200">
                  <div className="flex items-center space-x-1">
                    <Bed className="w-5 h-5 text-primary-600" />
                    <span className="text-sm font-medium">{property.bedrooms}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Bath className="w-5 h-5 text-primary-600" />
                    <span className="text-sm font-medium">{property.bathrooms}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Square className="w-5 h-5 text-primary-600" />
                    <span className="text-sm font-medium">{property.area_sqft} {sqftUnit}</span>
                  </div>
                </div>

                <button type="button" className="w-full mt-4 btn-primary">
                  {contentText(settings, 'property-view-details', 'View Details')}
                </button>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default PropertyGrid;
