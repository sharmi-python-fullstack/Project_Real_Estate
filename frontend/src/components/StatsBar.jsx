import React from 'react';
import { Award, Building, TrendingUp, Users } from 'lucide-react';

const fallbackStats = [
  { icon: 'BUILDING', value: '500+', label: 'Properties Sold' },
  { icon: 'USERS', value: '1000+', label: 'Happy Clients' },
  { icon: 'AWARD', value: '15+', label: 'Years Experience' },
  { icon: 'TRENDING', value: '98%', label: 'Client Satisfaction' },
];

const icons = { BUILDING: Building, USERS: Users, AWARD: Award, TRENDING: TrendingUp };

const StatsBar = ({ stats }) => {
  const displayedStats = stats?.length ? stats : fallbackStats;

  return (
    <div className="bg-primary-800 py-16">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
          {displayedStats.map((stat) => {
            const Icon = icons[stat.icon] || Building;
            return (
              <div key={stat.id || stat.label} className="text-center">
                <div className="flex justify-center mb-4"><Icon className="w-12 h-12 text-accent-400" /></div>
                <div className="text-4xl font-bold text-white mb-2">{stat.value}</div>
                <div className="text-gray-300">{stat.label}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default StatsBar;
