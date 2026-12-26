import React, { useEffect, useState } from 'react';
import AgentSection from '../components/AgentSection';
import ContactSection from '../components/ContactSection';
import FloatingContactActions from '../components/FloatingContactActions';
import Footer from '../components/Footer';
import Hero from '../components/Hero';
import Navbar from '../components/Navbar';
import NeighborhoodHighlights from '../components/NeighborhoodHighlights';
import PropertyAssistant from '../components/PropertyAssistant';
import PropertyGrid from '../components/PropertyGrid';
import PropertyModal from '../components/PropertyModal';
import StatsBar from '../components/StatsBar';
import TestimonialSection from '../components/TestimonialSection';
import { getProperties, getPropertyBySlug, getSiteSettings } from '../services/api';
import { contentText } from '../services/content';

const Home = () => {
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [settings, setSettings] = useState(null);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [showModal, setShowModal] = useState(false);

  const fetchProperties = async (searchFilters = {}) => {
    setLoading(true);
    try {
      const data = await getProperties(searchFilters);
      setProperties(data.results || data);
    } catch (error) {
      console.error('Failed to fetch properties:', error);
      setProperties([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProperties();
    getSiteSettings().then(setSettings).catch((error) => console.error('Failed to fetch site settings:', error));
  }, []);

  const handlePropertyClick = async (slug) => {
    try {
      const property = await getPropertyBySlug(slug);
      setSelectedProperty(property);
      setShowModal(true);
    } catch (error) {
      console.error('Failed to fetch property details:', error);
    }
  };

  const handleScheduleTour = () => {
    setShowModal(false);
    document.getElementById('contact')?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen">
      <Navbar settings={settings} />
      <Hero onSearch={fetchProperties} settings={settings} />
      <StatsBar stats={settings?.stats} />
      <section id="properties" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="section-title">{settings?.featured_title || 'Featured Properties'}</h2>
            <p className="section-subtitle">{settings?.featured_subtitle || 'Handpicked selection of our finest properties for you'}</p>
          </div>
          {loading ? <div className="text-center py-12 text-xl text-gray-600">{contentText(settings, 'properties-loading', 'Loading properties...')}</div> : <PropertyGrid properties={properties} onPropertyClick={handlePropertyClick} settings={settings} />}
        </div>
      </section>
      <NeighborhoodHighlights settings={settings} />
      <AgentSection settings={settings} />
      <TestimonialSection settings={settings} />
      <ContactSection prefilledProperty={selectedProperty} settings={settings} />
      <Footer settings={settings} />
      <PropertyAssistant settings={settings} />
      <FloatingContactActions settings={settings} />
      {showModal && selectedProperty && <PropertyModal property={selectedProperty} onClose={() => setShowModal(false)} onScheduleTour={handleScheduleTour} settings={settings} />}
    </div>
  );
};

export default Home;
