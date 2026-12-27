import React, { useCallback, useEffect, useState } from 'react';
import AgentSection from '../components/AgentSection';
import AuthModal from '../components/AuthModal';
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
import {
  clearStoredToken,
  fetchMyAccount,
  getProperties,
  getPropertyBySlug,
  getSiteSettings,
  getStoredToken,
} from '../services/api';
import { contentText } from '../services/content';
import { demoSiteSettings } from '../services/demoData';

const HASH_TO_LEGAL = {
  '#privacy-policy': 'Privacy Policy',
  '#terms-of-service': 'Terms of Service',
  '#cookie-policy': 'Cookie Policy',
};

const NEIGHBORHOOD_TO_CITY = {
  downtown: 'New York',
  beachfront: 'Miami',
  suburban: 'Austin',
  'mountain view': 'Denver',
};

const Home = () => {
  const [properties, setProperties] = useState([]);
  const [allProperties, setAllProperties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [hasActiveFilter, setHasActiveFilter] = useState(false);
  const [settings, setSettings] = useState(demoSiteSettings);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [prefilledContactProperty, setPrefilledContactProperty] = useState(null);
  const [prefilledInquiryType, setPrefilledInquiryType] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [legalDocument, setLegalDocument] = useState(null);
  const [authModalTab, setAuthModalTab] = useState(null);
  const [accountData, setAccountData] = useState(null);

  const fetchProperties = useCallback(async (searchFilters = {}) => {
    setLoading(true);
    setHasActiveFilter(Object.keys(searchFilters).length > 0);
    try {
      const data = await getProperties(searchFilters);
      const list = data.results || data;
      const safeList = Array.isArray(list) ? list : [];
      setProperties(safeList);
      if (Object.keys(searchFilters).length === 0) {
        setAllProperties(safeList);
      }
    } catch (error) {
      console.error('Failed to fetch properties:', error);
      setProperties([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const refreshAccount = useCallback(async () => {
    if (!getStoredToken()) return;
    try {
      const account = await fetchMyAccount();
      setAccountData(account);
    } catch {
      clearStoredToken();
      setAccountData(null);
    }
  }, []);

  useEffect(() => {
    fetchProperties();
    getSiteSettings()
      .then((data) => {
        if (data && Object.keys(data).length > 0) {
          setSettings(data);
        }
      })
      .catch((error) => console.error('Failed to fetch site settings:', error));
    refreshAccount();
  }, [fetchProperties, refreshAccount]);

  useEffect(() => {
    if (settings?.site_title) {
      document.title = settings.site_title;
    }
    const metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc && settings?.site_meta_description) {
      metaDesc.setAttribute('content', settings.site_meta_description);
    }
  }, [settings?.site_title, settings?.site_meta_description]);

  useEffect(() => {
    const syncLegalFromHash = () => {
      const matched = HASH_TO_LEGAL[window.location.hash];
      if (matched) setLegalDocument(matched);
    };
    syncLegalFromHash();
    window.addEventListener('hashchange', syncLegalFromHash);
    return () => window.removeEventListener('hashchange', syncLegalFromHash);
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

  const handleScheduleTour = (property) => {
    setShowModal(false);
    setPrefilledContactProperty(property);
    setPrefilledInquiryType('SCHEDULE_TOUR');
    document.getElementById('contact')?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleBookProperty = (property) => {
    setShowModal(false);
    setPrefilledContactProperty(property);
    setPrefilledInquiryType('BOOK_PROPERTY');
    document.getElementById('contact')?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSelectNeighborhood = (neighborhood) => {
    const mappedCity = NEIGHBORHOOD_TO_CITY[neighborhood.name.toLowerCase()];
    if (mappedCity) {
      fetchProperties({ city: mappedCity });
    } else {
      fetchProperties({ search: neighborhood.name });
    }
    document.getElementById('properties')?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleServiceInquiry = (service) => {
    setPrefilledContactProperty(null);
    setPrefilledInquiryType(service.default_inquiry_type || 'BUY');
  };

  const handleAuthSuccess = async (authResponse) => {
    setAccountData({
      user: authResponse.user,
      inquiries: authResponse.inquiries || [],
      notifications: authResponse.notifications || [],
    });
    await refreshAccount();
  };

  const handleLogoutSuccess = () => {
    setAccountData(null);
  };

  const handleCloseLegal = () => {
    setLegalDocument(null);
    if (HASH_TO_LEGAL[window.location.hash]) {
      window.history.replaceState(null, '', window.location.pathname + window.location.search);
    }
  };

  return (
    <div className="min-h-screen">
      <Navbar
        settings={settings}
        currentUser={accountData?.user}
        onOpenAuth={(tab) => setAuthModalTab(tab)}
      />
      <Hero onSearch={fetchProperties} settings={settings} />
      <StatsBar stats={settings?.stats} />
      <section id="properties" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="section-title">{settings?.featured_title || 'Featured Properties'}</h2>
            <p className="section-subtitle">{settings?.featured_subtitle || 'Handpicked selection of our finest properties for you'}</p>
            {hasActiveFilter && !loading && (
              <button
                type="button"
                onClick={() => fetchProperties({})}
                className="text-sm font-semibold text-accent-700 hover:text-accent-800 underline"
              >
                {contentText(settings, 'properties-show-all-label', 'Show All Properties')}
              </button>
            )}
          </div>
          {loading ? (
            <div className="text-center py-12 text-xl text-gray-600">
              {contentText(settings, 'properties-loading', 'Loading properties...')}
            </div>
          ) : (
            <PropertyGrid
              properties={properties}
              onPropertyClick={handlePropertyClick}
              onResetFilters={() => fetchProperties({})}
              hasActiveFilter={hasActiveFilter}
              settings={settings}
            />
          )}
        </div>
      </section>
      <NeighborhoodHighlights settings={settings} onSelectNeighborhood={handleSelectNeighborhood} />
      <AgentSection settings={settings} />
      <TestimonialSection settings={settings} />
      <ContactSection
        prefilledProperty={prefilledContactProperty}
        prefilledInquiryType={prefilledInquiryType}
        properties={allProperties.length ? allProperties : properties}
        settings={settings}
        currentUser={accountData?.user}
        onOpenAuth={(tab) => setAuthModalTab(tab)}
        onInquiryCreated={refreshAccount}
      />
      <Footer
        settings={settings}
        legalDocument={legalDocument}
        onOpenLegal={(doc) => setLegalDocument(doc)}
        onCloseLegal={handleCloseLegal}
        onFilterProperties={fetchProperties}
        onSelectServiceInquiry={handleServiceInquiry}
      />
      <PropertyAssistant
        settings={settings}
        properties={allProperties.length ? allProperties : properties}
        currentUser={accountData?.user}
        onViewProperty={handlePropertyClick}
        onOpenLegal={(doc) => setLegalDocument(doc)}
        onInquiryCreated={refreshAccount}
      />
      <FloatingContactActions settings={settings} />

      {showModal && selectedProperty && (
        <PropertyModal
          property={selectedProperty}
          onClose={() => setShowModal(false)}
          onScheduleTour={handleScheduleTour}
          onBookProperty={handleBookProperty}
          settings={settings}
        />
      )}

      {authModalTab && (
        <AuthModal
          initialTab={authModalTab}
          accountData={accountData}
          stageChoices={settings?.stage_choices}
          onClose={() => setAuthModalTab(null)}
          onAuthSuccess={handleAuthSuccess}
          onLogoutSuccess={handleLogoutSuccess}
          onRefreshAccount={refreshAccount}
        />
      )}
    </div>
  );
};

export default Home;
