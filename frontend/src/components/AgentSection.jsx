import React, { useEffect, useState } from 'react';
import { Phone, Mail } from 'lucide-react';
import { getAgents, getMediaUrl } from '../services/api';
import { contentText } from '../services/content';

const AgentSection = ({ settings }) => {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAgents = async () => {
      try {
        const data = await getAgents();
        const list = data.results || data;
        setAgents(Array.isArray(list) ? list : []);
      } catch (error) {
        console.error('Failed to fetch agents:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchAgents();
  }, []);

  if (loading) {
    return (
      <div id="agents" className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center">
            <div className="text-xl text-gray-600">{contentText(settings, 'agents-loading', 'Loading agents...')}</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div id="agents" className="py-20 bg-gray-50">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <h2 className="section-title">{settings?.agents_title || 'Meet Our Expert Agents'}</h2>
          <p className="section-subtitle">
            {settings?.agents_subtitle || 'Our dedicated team of professionals is here to guide you every step of the way'}
          </p>
        </div>

        {agents.length === 0 ? (
          <p className="text-center text-gray-600">{contentText(settings, 'agents-empty', 'No agents are listed at this time.')}</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {agents.map((agent) => {
              const photoSrc = getMediaUrl(agent.photo || agent.photo_url);
              return (
                <div
                  key={agent.id}
                  className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-2xl transition-shadow duration-300 flex flex-col"
                >
                  <div className="h-80 overflow-hidden bg-gradient-to-br from-primary-500 to-primary-700">
                    {photoSrc ? (
                      <img
                        src={photoSrc}
                        alt={agent.name}
                        className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <span className="text-white text-6xl font-bold">{agent.name[0]}</span>
                      </div>
                    )}
                  </div>

                  <div className="p-6 flex-1 flex flex-col justify-between">
                    <div>
                      <h3 className="text-xl font-bold text-primary-900 mb-1">{agent.name}</h3>
                      <p className="text-accent-600 font-semibold mb-4">{agent.role}</p>
                      <p className="text-gray-600 text-sm mb-6 line-clamp-3">{agent.bio}</p>
                    </div>

                    <div className="space-y-2 border-t border-gray-200 pt-4">
                      <a
                        href={`tel:${agent.phone}`}
                        className="flex items-center space-x-2 text-primary-700 hover:text-accent-600 transition-colors"
                      >
                        <Phone className="w-4 h-4 shrink-0" />
                        <span className="text-sm">{agent.phone}</span>
                      </a>
                      <a
                        href={`mailto:${agent.email}`}
                        className="flex items-center space-x-2 text-primary-700 hover:text-accent-600 transition-colors"
                      >
                        <Mail className="w-4 h-4 shrink-0" />
                        <span className="text-sm truncate">{agent.email}</span>
                      </a>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default AgentSection;
