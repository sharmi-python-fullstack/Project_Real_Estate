import React from 'react';
import { Bed, Bath, Square, MapPin } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const PropertyGrid = ({ properties, onPropertyClick, settings }) => {
  if (!properties || properties.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-xl text-gray-600">{contentText(settings, 'properties-empty', 'No properties found matching your criteria.')}</p>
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
    return status.replace('_', ' ');
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
      {properties.map((property) => (
        <div
          key={property.id}
          className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-2xl transition-shadow duration-300 cursor-pointer"
          onClick={() => onPropertyClick(property.slug)}
        >
          {/* Image */}
          <div className="relative h-64 overflow-hidden">
            {property.cover_image ? (
              <img
                src={getMediaUrl(property.cover_image)}
                alt={property.title}
                className="w-full h-full object-cover hover:scale-110 transition-transform duration-300"
              />
            ) : (
              <div className="w-full h-full bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
                <span className="text-white text-4xl font-bold">{property.title[0]}</span>
              </div>
            )}
            
            {/* Status Badge */}
            <div className={`absolute top-4 left-4 ${getStatusBadgeColor(property.status)} text-white px-4 py-2 rounded-full text-sm font-semibold`}>
              {getStatusLabel(property.status)}
            </div>
            
            {/* Featured Badge */}
            {property.is_featured && (
              <div className="absolute top-4 right-4 bg-accent-500 text-white px-4 py-2 rounded-full text-sm font-semibold">
                {contentText(settings, 'property-featured', 'Featured')}
              </div>
            )}
          </div>

          {/* Content */}
          <div className="p-6">
            <div className="text-2xl font-bold text-accent-600 mb-2">
              {formatPrice(property.price)}
            </div>
            <h3 className="text-xl font-semibold text-primary-900 mb-2 line-clamp-1">
              {property.title}
            </h3>
            <div className="flex items-center text-gray-600 mb-4">
              <MapPin className="w-4 h-4 mr-1" />
              <span className="text-sm">{property.address}</span>
            </div>

            {/* Property Features */}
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
                <span className="text-sm font-medium">{property.area_sqft} sqft</span>
              </div>
            </div>

            <button className="w-full mt-4 btn-primary">
              {contentText(settings, 'property-view-details', 'View Details')}
            </button>
          </div>
        </div>
      ))}
    </div>
  );
};

export default PropertyGrid;
