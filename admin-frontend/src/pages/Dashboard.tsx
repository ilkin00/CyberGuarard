import { useState, useEffect } from 'react';
import { 
  Users, 
  Newspaper, 
  MessageSquare, 
  Coins,
  TrendingUp,
  UserPlus,
  Eye,
  Shield
} from 'lucide-react';
import api from '../services/api';

interface Stats {
  total_users: number;
  total_news: number;
  total_forum_posts: number;
  total_transactions: number;
  total_revenue: number;
}

export const Dashboard = () => {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get('/admin/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Stats error:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  const statCards = [
    {
      title: 'Toplam Kullanıcı',
      value: stats?.total_users || 0,
      icon: Users,
      color: 'blue',
    },
    {
      title: 'Toplam Haber',
      value: stats?.total_news || 0,
      icon: Newspaper,
      color: 'green',
    },
    {
      title: 'Forum Gönderileri',
      value: stats?.total_forum_posts || 0,
      icon: MessageSquare,
      color: 'purple',
    },
    {
      title: 'Toplam Gelir',
      value: `${(stats?.total_revenue || 0).toFixed(2)} ₺`,
      icon: Coins,
      color: 'yellow',
    },
  ];

  const colorClasses = {
    blue: 'bg-blue-500',
    green: 'bg-green-500',
    purple: 'bg-purple-500',
    yellow: 'bg-yellow-500',
  };

  const iconColors = {
    blue: 'text-blue-600',
    green: 'text-green-600',
    purple: 'text-purple-600',
    yellow: 'text-yellow-600',
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500">Platform genel istatistikler</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((stat, index) => (
          <div key={index} className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow duration-200">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm text-gray-500">{stat.title}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
              </div>
              <div className={`p-3 rounded-lg ${colorClasses[stat.color as keyof typeof colorClasses]} bg-opacity-10`}>
                <stat.icon className={`w-6 h-6 ${iconColors[stat.color as keyof typeof iconColors]}`} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h3 className="font-semibold text-lg mb-4">📊 Hızlı İstatistikler</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center border-b pb-2">
              <span className="text-gray-600">Admin Kullanıcılar</span>
              <span className="font-semibold">1</span>
            </div>
            <div className="flex justify-between items-center border-b pb-2">
              <span className="text-gray-600">Abone Kullanıcılar</span>
              <span className="font-semibold">{stats?.total_users ? Math.floor(stats.total_users * 0.3) : 0}</span>
            </div>
            <div className="flex justify-between items-center border-b pb-2">
              <span className="text-gray-600">Premium Haberler</span>
              <span className="font-semibold">{stats?.total_news ? Math.floor(stats.total_news * 0.2) : 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Toplam İşlem</span>
              <span className="font-semibold">{stats?.total_transactions || 0}</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h3 className="font-semibold text-lg mb-4">🔄 Son Aktiviteler</h3>
          <div className="space-y-3">
            <div className="flex items-center gap-3 text-sm border-b pb-2">
              <UserPlus className="w-4 h-4 text-green-500" />
              <span>Yeni kullanıcı kaydı</span>
              <span className="text-gray-500 ml-auto">az önce</span>
            </div>
            <div className="flex items-center gap-3 text-sm border-b pb-2">
              <Newspaper className="w-4 h-4 text-blue-500" />
              <span>Yeni haber eklendi</span>
              <span className="text-gray-500 ml-auto">5 dk</span>
            </div>
            <div className="flex items-center gap-3 text-sm border-b pb-2">
              <TrendingUp className="w-4 h-4 text-yellow-500" />
              <span>Yeni abonelik alındı</span>
              <span className="text-gray-500 ml-auto">15 dk</span>
            </div>
            <div className="flex items-center gap-3 text-sm">
              <MessageSquare className="w-4 h-4 text-purple-500" />
              <span>Yeni forum yanıtı</span>
              <span className="text-gray-500 ml-auto">30 dk</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
