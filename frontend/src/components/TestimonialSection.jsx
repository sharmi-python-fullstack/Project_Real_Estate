import React, { useEffect, useState } from 'react';
import { Star, Quote } from 'lucide-react';
import { getTestimonials, getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const TestimonialSection = ({ settings }) => {
  const [testimonials, setTestimonials] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTestimonials = async () => {
      try {
        const data = await getTestimonials();
        const list = data.results || data;
        setTestimonials(Array.isArray(list) ? list : []);
      } catch (error) {
        console.error('Failed to fetch testimonials:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchTestimonials();
  }, []);

  if (loading) {
    return (
      <div id="testimonials" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center">
            <div className="text-xl text-gray-600">{contentText(settings, 'testimonials-loading', 'Loading testimonials...')}</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div id="testimonials" className="py-20 bg-white">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <h2 className="section-title">{settings?.testimonials_title || 'What Our Clients Say'}</h2>
          <p className="section-subtitle">
            {settings?.testimonials_subtitle || "Don't just take our word for it - hear from our satisfied clients"}
          </p>
        </div>

        {testimonials.length === 0 ? (
          <p className="text-center text-gray-600">{contentText(settings, 'testimonials-empty', 'No testimonials available yet.')}</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {testimonials.map((testimonial) => {
              const photoSrc = getMediaUrl(testimonial.photo || testimonial.photo_url);
              return (
                <div
                  key={testimonial.id}
                  className="bg-gray-50 rounded-xl p-8 shadow-md hover:shadow-xl transition-shadow duration-300 relative"
                >
                  <div className="absolute top-6 right-6 text-accent-200">
                    <Quote className="w-12 h-12" />
                  </div>

                  <div className="flex items-center mb-6">
                    {photoSrc ? (
                      <img
                        src={photoSrc}
                        alt={testimonial.client_name}
                        className="w-16 h-16 rounded-full object-cover mr-4 border-2 border-accent-200"
                      />
                    ) : (
                      <div className="w-16 h-16 rounded-full bg-primary-600 flex items-center justify-center mr-4">
                        <span className="text-white text-xl font-bold">
                          {testimonial.client_name[0]}
                        </span>
                      </div>
                    )}
                    <div>
                      <h4 className="font-bold text-primary-900">{testimonial.client_name}</h4>
                      <p className="text-sm text-gray-600">{testimonial.client_role}</p>
                    </div>
                  </div>

                  <div className="flex mb-4">
                    {[...Array(5)].map((_, index) => (
                      <Star
                        key={index}
                        className={`w-5 h-5 ${
                          index < testimonial.rating
                            ? 'text-accent-500 fill-accent-500'
                            : 'text-gray-300'
                        }`}
                      />
                    ))}
                  </div>

                  <p className="text-gray-700 leading-relaxed italic">
                    "{testimonial.quote}"
                  </p>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default TestimonialSection;
