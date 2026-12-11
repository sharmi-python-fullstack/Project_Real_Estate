import React from 'react';
import { MapPin } from 'lucide-react';
import { getMediaUrl } from '../services/api';

const fallbackNeighborhoods = [
  { name: 'Downtown', description: 'Urban living at its finest with restaurants, shops, and nightlife', display_image: 'https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?auto=format&fit=crop&w=800&q=80' },
  { name: 'Beachfront', description: 'Luxurious coastal properties with stunning ocean views', display_image: 'https://images.unsplash.com/photo-1559827260-dc66d52bef19?auto=format&fit=crop&w=800&q=80' },
  { name: 'Suburban', description: 'Family-friendly neighborhoods with excellent schools', display_image: 'https://images.unsplash.com/photo-1560518883-ce09059eeffa?auto=format&fit=crop&w=800&q=80' },
  { name: 'Mountain View', description: 'Peaceful retreats with breathtaking natural surroundings', display_image: 'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?auto=format&fit=crop&w=800&q=80' },
];

const NeighborhoodHighlights = ({ settings }) => {
  const neighborhoods = settings?.neighborhoods?.length ? settings.neighborhoods : fallbackNeighborhoods;

  return (
    <div className="py-20 bg-white">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <h2 className="section-title">{settings?.neighborhoods_title || 'Explore Neighborhoods'}</h2>
          <p className="section-subtitle">{settings?.neighborhoods_subtitle || 'Discover the perfect community that matches your lifestyle'}</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {neighborhoods.map((neighborhood) => (
            <article key={neighborhood.id || neighborhood.name} className="group relative h-80 rounded-xl overflow-hidden shadow-lg hover:shadow-2xl transition-all duration-300">
              <img src={getMediaUrl(neighborhood.display_image)} alt={neighborhood.name} className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500" />
              <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/40 to-transparent" />
              <div className="absolute bottom-0 left-0 right-0 p-6 text-white">
                <div className="flex items-center mb-2"><MapPin className="w-5 h-5 mr-2 text-accent-400" /><h3 className="text-2xl font-bold">{neighborhood.name}</h3></div>
                <p className="text-gray-200">{neighborhood.description}</p>
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
};

export default NeighborhoodHighlights;
