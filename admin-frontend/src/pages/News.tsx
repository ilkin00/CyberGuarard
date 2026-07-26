import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, Edit, Trash2, Eye, Search, EyeOff, Newspaper } from 'lucide-react';
import api from '../services/api';

interface News {
  id: number;
  title: string;
  content: string;
  is_premium: boolean;
  is_published: boolean;
  view_count: number;
  created_at: string;
  author: string;
}

export const News = () => {
  const navigate = useNavigate();
  const [news, setNews] = useState<News[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [total, setTotal] = useState(0);

  useEffect(() => {
    fetchNews();
  }, []);

  const fetchNews = async () => {
    try {
      const response = await api.get('/admin/news');
      setNews(response.data.news || []);
      setTotal(response.data.total || 0);
    } catch (error) {
      console.error('News error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number, title: string) => {
    if (!confirm(`"${title}" haberini silmek istediğinize emin misiniz?`)) return;
    
    try {
      await api.delete(`/admin/news/${id}`);
      fetchNews();
    } catch (error) {
      alert('Haber silinirken hata oluştu');
    }
  };

  const togglePublish = async (id: number) => {
    try {
      await api.put(`/admin/news/${id}/toggle`);
      fetchNews();
    } catch (error) {
      alert('Haber durumu güncellenirken hata oluştu');
    }
  };

  const filteredNews = news.filter(item =>
    item.title.toLowerCase().includes(search.toLowerCase())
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
          <h1 className="text-2xl font-bold text-gray-900">📰 Haber Yönetimi</h1>
          <p className="text-gray-500">Toplam {total} haber</p>
        </div>
        <button
          onClick={() => navigate('/admin/news/create')}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          Yeni Haber
        </button>
      </div>

      {/* Arama */}
      <div className="card p-4 mb-6">
        <div className="flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px] relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Haber ara..."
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
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Başlık</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Yazar</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tür</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Durum</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Görüntülenme</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tarih</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">İşlem</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredNews.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 text-sm font-medium">{item.id}</td>
                  <td className="px-4 py-3">
                    <div className="font-medium text-gray-900">{item.title}</div>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">{item.author || 'Bilinmiyor'}</td>
                  <td className="px-4 py-3">
                    {item.is_premium ? (
                      <span className="badge badge-warning">Premium</span>
                    ) : (
                      <span className="badge badge-info">Normal</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {item.is_published ? (
                      <span className="badge badge-success">Yayında</span>
                    ) : (
                      <span className="badge badge-danger">Taslak</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">{item.view_count}</td>
                  <td className="px-4 py-3 text-sm text-gray-500">
                    {new Date(item.created_at).toLocaleDateString('tr-TR')}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button
                        onClick={() => navigate(`/admin/news/${item.id}`)}
                        className="text-blue-500 hover:text-blue-700"
                        title="Görüntüle"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => navigate(`/admin/news/${item.id}/edit`)}
                        className="text-yellow-500 hover:text-yellow-700"
                        title="Düzenle"
                      >
                        <Edit className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => togglePublish(item.id)}
                        className={`${item.is_published ? 'text-gray-500 hover:text-gray-700' : 'text-green-500 hover:text-green-700'}`}
                        title={item.is_published ? 'Yayından kaldır' : 'Yayınla'}
                      >
                        {item.is_published ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                      <button
                        onClick={() => handleDelete(item.id, item.title)}
                        className="text-red-500 hover:text-red-700"
                        title="Sil"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
