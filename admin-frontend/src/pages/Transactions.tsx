import { useState, useEffect } from 'react';
import { Search, Coins, TrendingUp, TrendingDown, Filter, Calendar } from 'lucide-react';
import api from '../services/api';

interface Transaction {
  id: number;
  amount: number;
  transaction_type: string;
  description: string;
  status: string;
  created_at: string;
  wallet_id: number;
}

export const Transactions = () => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [total, setTotal] = useState(0);
  const [filterType, setFilterType] = useState('');
  const [stats, setStats] = useState({
    total_deposit: 0,
    total_subscription: 0,
    total_refund: 0,
    total_amount: 0
  });

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      const response = await api.get('/admin/transactions');
      setTransactions(response.data.transactions || []);
      setTotal(response.data.total || 0);
      
      // İstatistikleri hesapla
      const txData = response.data.transactions || [];
      const depositTotal = txData
        .filter((t: Transaction) => t.transaction_type === 'deposit' && t.status === 'completed')
        .reduce((sum: number, t: Transaction) => sum + t.amount, 0);
      const subscriptionTotal = txData
        .filter((t: Transaction) => t.transaction_type === 'subscription' && t.status === 'completed')
        .reduce((sum: number, t: Transaction) => sum + t.amount, 0);
      const refundTotal = txData
        .filter((t: Transaction) => t.transaction_type === 'refund' && t.status === 'completed')
        .reduce((sum: number, t: Transaction) => sum + t.amount, 0);
      
      setStats({
        total_deposit: depositTotal,
        total_subscription: subscriptionTotal,
        total_refund: refundTotal,
        total_amount: depositTotal + subscriptionTotal + refundTotal
      });
    } catch (error) {
      console.error('Transactions error:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      'deposit': 'Yükleme',
      'subscription': 'Abonelik',
      'refund': 'İade'
    };
    return labels[type] || type;
  };

  const getTypeColor = (type: string) => {
    const colors: Record<string, string> = {
      'deposit': 'badge-success',
      'subscription': 'badge-warning',
      'refund': 'badge-danger'
    };
    return colors[type] || 'badge-info';
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      'completed': 'badge-success',
      'pending': 'badge-warning',
      'failed': 'badge-danger'
    };
    return colors[status] || 'badge-gray';
  };

  const filteredTransactions = transactions.filter(tx => {
    const matchSearch = tx.id.toString().includes(search) ||
      tx.description?.toLowerCase().includes(search.toLowerCase()) ||
      getTypeLabel(tx.transaction_type).toLowerCase().includes(search.toLowerCase());
    const matchType = filterType === '' || tx.transaction_type === filterType;
    return matchSearch && matchType;
  });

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
          <h1 className="text-2xl font-bold text-gray-900">📜 İşlem Yönetimi</h1>
          <p className="text-gray-500">Toplam {total} işlem</p>
        </div>
      </div>

      {/* İstatistik Kartları */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
        <div className="stat-card border-l-4 border-green-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Yükleme</div>
              <div className="stat-number">{stats.total_deposit.toFixed(2)} ₺</div>
            </div>
            <div className="stat-icon text-green-500"><TrendingUp className="w-8 h-8" /></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-yellow-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Abonelik Geliri</div>
              <div className="stat-number">{stats.total_subscription.toFixed(2)} ₺</div>
            </div>
            <div className="stat-icon text-yellow-500"><Coins className="w-8 h-8" /></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-red-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam İade</div>
              <div className="stat-number">{stats.total_refund.toFixed(2)} ₺</div>
            </div>
            <div className="stat-icon text-red-500"><TrendingDown className="w-8 h-8" /></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-purple-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Hacim</div>
              <div className="stat-number">{stats.total_amount.toFixed(2)} ₺</div>
            </div>
            <div className="stat-icon text-purple-500"><Coins className="w-8 h-8" /></div>
          </div>
        </div>
      </div>

      {/* Arama ve Filtre */}
      <div className="card p-4 mb-6">
        <div className="flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px] relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="İşlem ara..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
            />
          </div>
          <div className="min-w-[150px]">
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
            >
              <option value="">Tüm Türler</option>
              <option value="deposit">Yükleme</option>
              <option value="subscription">Abonelik</option>
              <option value="refund">İade</option>
            </select>
          </div>
          <button
            onClick={() => setFilterType('')}
            className="btn-outline flex items-center gap-2"
          >
            <Filter className="w-4 h-4" />
            Temizle
          </button>
        </div>
      </div>

      {/* Tablo */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50">
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tür</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Miktar</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Açıklama</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Durum</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tarih</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Cüzdan</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredTransactions.length === 0 ? (
                <tr>
                  <td colSpan={7} className="text-center py-8 text-gray-500">
                    <Coins className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                    Henüz işlem bulunmuyor
                  </td>
                </tr>
              ) : (
                filteredTransactions.map((tx) => (
                  <tr key={tx.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 text-sm font-medium">{tx.id}</td>
                    <td className="px-4 py-3">
                      <span className={`badge ${getTypeColor(tx.transaction_type)}`}>
                        {getTypeLabel(tx.transaction_type)}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <div className={`font-bold ${tx.amount > 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {tx.amount.toFixed(2)} ₺
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {tx.description || '-'}
                    </td>
                    <td className="px-4 py-3">
                      <span className={`badge ${getStatusColor(tx.status)}`}>
                        {tx.status === 'completed' ? 'Tamamlandı' :
                         tx.status === 'pending' ? 'Bekliyor' :
                         tx.status === 'failed' ? 'Başarısız' : tx.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-500">
                      {new Date(tx.created_at).toLocaleString('tr-TR')}
                    </td>
                    <td className="px-4 py-3 text-sm">
                      <span className="font-medium">#{tx.wallet_id}</span>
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
