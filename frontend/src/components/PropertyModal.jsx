import React, { useState } from 'react';
import { X, Bed, Bath, Square, MapPin, ChevronLeft, ChevronRight } from 'lucide-react';
import { getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const PropertyModal = ({ property, onClose, onScheduleTour, onBookProperty, settings }) => {
  const [currentImageIndex, setCurrentImageIndex] = useState(0);

  if (!property) return null;

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
    }).format(price);
  };

  const galleryImages = (property.images || [])
    .map((img) => getMediaUrl(img.display_image || img.image || img.image_fallback_url))
    .filter(Boolean);

  const coverUrl = getMediaUrl(property.cover_image || property.cover_image_url);
  const images = galleryImages.length > 0 ? galleryImages : coverUrl ? [coverUrl] : [];

  const nextImage = () => {
    if (images.length > 0) {
      setCurrentImageIndex((prev) => (prev + 1) % images.length);
    }
  };

  const prevImage = () => {
    if (images.length > 0) {
      setCurrentImageIndex((prev) => (prev - 1 + images.length) % images.length);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black bg-opacity-75"
      role="dialog"
      aria-modal="true"
      aria-label={property.title}
    >
      <div className="bg-white rounded-2xl max-w-5xl w-full max-h-[90vh] overflow-y-auto">
        <div className="sticky top-0 z-10 bg-white border-b border-gray-200 p-6 flex justify-between items-center">
          <h2 className="text-2xl md:text-3xl font-bold text-primary-900">{property.title}</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close property details"
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {images.length > 0 && (
          <div className="relative h-80 md:h-96 bg-gray-900">
            <img
              src={images[currentImageIndex]}
              alt={property.title}
              className="w-full h-full object-cover"
            />

            {images.length > 1 && (
              <>
                <button
                  type="button"
                  onClick={prevImage}
                  aria-label="Previous property image"
                  className="absolute left-4 top-1/2 -translate-y-1/2 bg-white/90 p-2 rounded-full hover:bg-white transition-colors"
                >
                  <ChevronLeft className="w-6 h-6" />
                </button>
                <button
                  type="button"
                  onClick={nextImage}
                  aria-label="Next property image"
                  className="absolute right-4 top-1/2 -translate-y-1/2 bg-white/90 p-2 rounded-full hover:bg-white transition-colors"
                >
                  <ChevronRight className="w-6 h-6" />
                </button>
                <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-black/50 text-white px-3 py-1 rounded-full text-sm">
                  {currentImageIndex + 1} / {images.length}
                </div>
              </>
            )}
          </div>
        )}

        <div className="p-6">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between mb-6">
            <div className="text-3xl md:text-4xl font-bold text-accent-600 mb-4 md:mb-0">
              {formatPrice(property.price)}
            </div>
            <div className="flex items-center space-x-3">
              <span className="bg-primary-100 text-primary-800 px-4 py-2 rounded-full font-semibold text-sm">
                {property.status_label || property.status.replace('_', ' ')}
              </span>
              <span className="bg-accent-100 text-accent-800 px-4 py-2 rounded-full font-semibold text-sm">
                {property.property_type_label || property.property_type}
              </span>
            </div>
          </div>

          <div className="flex items-center text-gray-600 mb-6">
            <MapPin className="w-5 h-5 mr-2 shrink-0" />
            <span className="text-lg">{property.address}</span>
          </div>

          <div className="grid grid-cols-3 gap-4 mb-6 p-6 bg-gray-50 rounded-lg">
            <div className="text-center">
              <Bed className="w-8 h-8 text-primary-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-primary-900">{property.bedrooms}</div>
              <div className="text-sm text-gray-600">{contentText(settings, 'property-bedrooms', 'Bedrooms')}</div>
            </div>
            <div className="text-center">
              <Bath className="w-8 h-8 text-primary-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-primary-900">{property.bathrooms}</div>
              <div className="text-sm text-gray-600">{contentText(settings, 'property-bathrooms', 'Bathrooms')}</div>
            </div>
            <div className="text-center">
              <Square className="w-8 h-8 text-primary-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-primary-900">{property.area_sqft}</div>
              <div className="text-sm text-gray-600">{contentText(settings, 'property-area', 'Square Feet')}</div>
            </div>
          </div>

          <div className="mb-6">
            <h3 className="text-2xl font-bold text-primary-900 mb-4">{contentText(settings, 'property-about-heading', 'About This Property')}</h3>
            <p className="text-gray-700 leading-relaxed whitespace-pre-line">
              {property.description}
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <button
              type="button"
              onClick={() => onScheduleTour(property)}
              className="w-full btn-secondary text-base py-4"
            >
              {contentText(settings, 'property-tour-cta', 'Schedule a Tour for This Property')}
            </button>
            <button
              type="button"
              onClick={() => onBookProperty(property)}
              className="w-full btn-primary text-base py-4"
            >
              {contentText(settings, 'property-book-cta', 'Book This Property')}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PropertyModal;
