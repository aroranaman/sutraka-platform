import { useState, useEffect } from 'react';
import { Card } from '../ui/Card.jsx';
import { authService } from '../../services/auth.js';

export const StatsCards = () => {
  const [stats, setStats] = useState({
    totalUsers: 0,
    newUsersToday: 0,
    timestamp: null
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await authService.getStats();
        setStats(response.data);
      } catch (error) {
        console.error('Failed to fetch stats:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  const statCards = [
    {
      title: 'Total Users',
      value: stats.totalUsers,
      icon: '👥',
      color: 'text-blue-600',
    },
    {
      title: 'New Users Today',
      value: stats.newUsersToday,
      icon: '✨',
      color: 'text-green-600',
    },
    {
      title: 'Platform Status',
      value: 'Active',
      icon: '🚀',
      color: 'text-purple-600',
    },
  ];

  if (loading) {
    return (
      <div className="grid grid-cols-3 gap-6 mb-8">
        {[1, 2, 3].map((i) => (
          <Card key={i} className="animate-pulse">
            <div className="h-20"></div>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-3 gap-6 mb-8">
      {statCards.map((stat) => (
        <Card key={stat.title}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">{stat.title}</p>
              <p className={`text-2xl font-bold ${stat.color}`}>
                {stat.value}
              </p>
            </div>
            <div className="text-3xl">{stat.icon}</div>
          </div>
        </Card>
      ))}
    </div>
  );
};
