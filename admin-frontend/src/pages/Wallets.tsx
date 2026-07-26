import { useState, useEffect } from 'react';
import { Search, Wallet, Coins, User, Eye, TrendingUp, TrendingDown } from 'lucide-react';
import api from '../services/api';

interface WalletData {
  id: number;
  user_id: number;
  username: string;
  balance: number;
}

export const Wallets = () => {
  const [wallets, setWallets] = useState<WalletData[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [total, setTotal] = useState(0);
  const [stats, setStats] = useState({
    total_balance: 0,
    total_users: 0,
    avg_balance: 0
  });

  useEffect(() => {
    fetchWallets();
  }, []);

  const fetchWallets = async () => {
    try {
      const response = await api.get('/admin/wallets');
      setWallets(response.data.wallets || []);
      setTotal(response.data.total || 0);
      
      // İstatistikleri hesapla
      const walletsData = response.data.wallets || [];
      const totalBalance = walletsData.reduce((sum: number, w: WalletData) => sum + w.balance, 0);
      setStats({
        total_balance: totalBalance,
        total_users: walletsData.length,
        avg_balance: walletsData.length > 0 ? totalBalance / walletsData.length : 0
      });
    } catch (error) {
      console.error('Wallets error:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredWallets = wallets.filter(wallet =>
    wallet.username?.toLowerCase().includes(search.toLowerCase()) ||
    wallet.id.toString().includes(search)
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">💰 Cüzdan Yönetimi</h1>
          <p className="text-gray-500">Toplam {total} cüzdan</p>
        </div>
      </div>

      {/* İstatistik Kartları */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
        <div className="stat-card border-l-4 border-blue-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Bakiye</div>
              <div className="stat-number">{stats.total_balance.toFixed(2)} ₺</div>
            </div>
            <div className="stat-icon text-blue-500"><Coins className="w-8 h-8" /></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-green-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Kullanıcı</div>
              <div className="stat-number">{stats.total_users}</div>
            </div>
            <div className="stat-icon text-green-500"><User className="w-8 h-8" /></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-purple-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Ortalama Bakiye</div>
              <div className="stat-number">{stats.avg_balance.toFixed(2)} ₺</div>
            </div>
            <div className="stat-icon text-purple-500"><Wallet className="w-8 h-8" /></div>
          </div>
        </div>
      </div>

      {/* Arama */}
      <div className="card p-4 mb-6">
        <div className="flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px] relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Kullanıcı veya cüzdan ID ara..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
            />
          </div>
        </div>
      </div>

      {/* Tablo */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50">
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Kullanıcı</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Bakiye</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Durum</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">İşlem</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredWallets.length === 0 ? (
                <tr>
                  <td colSpan={5} className="text-center py-8 text-gray-500">
                    <Wallet className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                    Henüz cüzdan bulunmuyor
                  </td>
                </tr>
              ) : (
                filteredWallets.map((wallet) => (
                  <tr key={wallet.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 text-sm font-medium">{wallet.id}</td>
                    <td className="px-4 py-3">
                      <div className="font-medium text-gray-900">{wallet.username || 'Bilinmiyor'}</div>
                      <div className="text-xs text-gray-500">User ID: {wallet.user_id}</div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="font-bold text-lg">
                        {wallet.balance.toFixed(2)} ₺
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      {wallet.balance > 0 ? (
                        <span className="badge badge-success">Aktif</span>
                      ) : (
                        <span className="badge badge-gray">Boş</span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <button
                        onClick={() => window.location.href = `/admin/users/${wallet.user_id}`}
                        className="text-blue-500 hover:text-blue-700 p-1"
                        title="Kullanıcıyı Görüntüle"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
