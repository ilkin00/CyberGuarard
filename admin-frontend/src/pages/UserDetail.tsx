import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Shield, User, Mail, Calendar, Wallet, Coins } from 'lucide-react';
import api from '../services/api';

interface UserDetail {
  id: number;
  username: string;
  email: string;
  full_name: string;
  is_admin: boolean;
  is_active: boolean;
  is_subscribed: boolean;
  subscription_end_date: string | null;
  created_at: string;
  balance: number;
}

export const UserDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [user, setUser] = useState<UserDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [transactions, setTransactions] = useState<any[]>([]);

  useEffect(() => {
    fetchUser();
  }, [id]);

  const fetchUser = async () => {
    try {
      const response = await api.get(`/admin/users/${id}`);
      setUser(response.data);
      
      // İşlem geçmişini al
      const txResponse = await api.get('/admin/transactions?limit=10');
      setTransactions(txResponse.data.transactions || []);
    } catch (error) {
      console.error('Error:', error);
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

  if (!user) {
    return <div>Kullanıcı bulunamadı</div>;
  }

  return (
    <div>
      <button
        onClick={() => navigate('/admin/users')}
        className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Kullanıcı Listesine Dön
      </button>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profil Kartı */}
        <div className="lg:col-span-1 card p-6">
          <div className="text-center">
            <div className="w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 text-3xl mx-auto mb-4">
              {user.full_name?.charAt(0) || user.username.charAt(0)}
            </div>
            <h2 className="text-xl font-bold">{user.full_name}</h2>
            <p className="text-gray-500">@{user.username}</p>
            <div className="flex justify-center gap-2 mt-3">
              {user.is_admin ? (
                <span className="badge badge-success">Admin</span>
              ) : (
                <span className="badge badge-info">Kullanıcı</span>
              )}
              {user.is_subscribed ? (
                <span className="badge badge-success">Abone</span>
              ) : (
                <span className="badge badge-gray">Normal</span>
              )}
            </div>
            <div className="mt-4 space-y-2 text-sm text-left">
              <div className="flex items-center gap-2">
                <Mail className="w-4 h-4 text-gray-400" />
                <span>{user.email}</span>
              </div>
              <div className="flex items-center gap-2">
                <Calendar className="w-4 h-4 text-gray-400" />
                <span>Kayıt: {new Date(user.created_at).toLocaleDateString('tr-TR')}</span>
              </div>
              {user.subscription_end_date && (
                <div className="flex items-center gap-2">
                  <Calendar className="w-4 h-4 text-gray-400" />
                  <span>Abonelik Bitiş: {new Date(user.subscription_end_date).toLocaleDateString('tr-TR')}</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Cüzdan ve İşlemler */}
        <div className="lg:col-span-2 space-y-6">
          {/* Cüzdan */}
          <div className="card p-6">
            <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <Wallet className="w-5 h-5 text-blue-600" />
              Cüzdan Bilgileri
            </h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-blue-50 p-4 rounded-lg text-center">
                <div className="text-3xl font-bold text-blue-600">{user.balance.toFixed(2)} ₺</div>
                <div className="text-sm text-gray-600">Güncel Bakiye</div>
              </div>
              <div className="bg-green-50 p-4 rounded-lg text-center">
                <div className="text-3xl font-bold text-green-600">
                  {transactions.filter(t => t.transaction_type === 'deposit').length}
                </div>
                <div className="text-sm text-gray-600">Toplam İşlem</div>
              </div>
            </div>
          </div>

          {/* Son İşlemler */}
          <div className="card p-6">
            <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <Coins className="w-5 h-5 text-yellow-600" />
              Son İşlemler
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="px-3 py-2 text-left text-xs font-medium text-gray-500">Tarih</th>
                    <th className="px-3 py-2 text-left text-xs font-medium text-gray-500">Tür</th>
                    <th className="px-3 py-2 text-left text-xs font-medium text-gray-500">Miktar</th>
                    <th className="px-3 py-2 text-left text-xs font-medium text-gray-500">Durum</th>
                  </tr>
                </thead>
                <tbody>
                  {transactions.slice(0, 5).map((tx) => (
                    <tr key={tx.id} className="border-b">
                      <td className="px-3 py-2 text-sm">{new Date(tx.created_at).toLocaleDateString('tr-TR')}</td>
                      <td className="px-3 py-2">
                        <span className="badge badge-info">{tx.transaction_type}</span>
                      </td>
                      <td className={`px-3 py-2 text-sm font-bold ${tx.amount > 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {tx.amount} ₺
                      </td>
                      <td className="px-3 py-2">
                        <span className="badge badge-success">{tx.status}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
