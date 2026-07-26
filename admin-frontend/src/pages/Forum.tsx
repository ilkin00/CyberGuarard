import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Plus, Edit, Trash2, Eye, Search, 
  Pin, Lock, Unlock, MessageCircle,
  X
} from 'lucide-react';
import api from '../services/api';

interface ForumPost {
  id: number;
  title: string;
  content: string;
  view_count: number;
  like_count: number;
  is_pinned: boolean;
  is_locked: boolean;
  created_at: string;
  author: string;
  category: string;
  reply_count: number;
}

interface ForumCategory {
  id: number;
  name: string;
  description: string;
}

export const Forum = () => {
  const navigate = useNavigate();
  const [posts, setPosts] = useState<ForumPost[]>([]);
  const [categories, setCategories] = useState<ForumCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [total, setTotal] = useState(0);
  const [showModal, setShowModal] = useState(false);
  const [editingPost, setEditingPost] = useState<ForumPost | null>(null);
  const [formData, setFormData] = useState({
    title: '',
    content: '',
    category_id: 1,
    is_pinned: false,
    is_locked: false,
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    fetchPosts();
    fetchCategories();
  }, []);

  const fetchPosts = async () => {
    try {
      const response = await api.get('/admin/forum');
      setPosts(response.data.posts || []);
      setTotal(response.data.total || 0);
    } catch (error) {
      console.error('Forum error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCategories = async () => {
    try {
      const response = await api.get('/api/forum/categories');
      setCategories(response.data || []);
      if (response.data.length > 0) {
        setFormData(prev => ({ ...prev, category_id: response.data[0].id }));
      }
    } catch (error) {
      console.error('Categories error:', error);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      if (editingPost) {
        await api.put(`/admin/forum/${editingPost.id}`, formData);
        setSuccess('Forum postası güncellendi!');
      } else {
        await api.post('/api/forum/posts', formData);
        setSuccess('Forum postası oluşturuldu!');
      }
      setTimeout(() => {
        setShowModal(false);
        setEditingPost(null);
        setFormData({ title: '', content: '', category_id: 1, is_pinned: false, is_locked: false });
        fetchPosts();
      }, 1000);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Bir hata oluştu');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number, title: string) => {
    if (!confirm(`"${title}" postasını silmek istediğinize emin misiniz?`)) return;
    
    try {
      await api.delete(`/admin/forum/${id}`);
      fetchPosts();
    } catch (error) {
      alert('Posta silinirken hata oluştu');
    }
  };

  const togglePin = async (id: number, currentStatus: boolean) => {
    try {
      await api.put(`/admin/forum/${id}`, { is_pinned: !currentStatus });
      fetchPosts();
    } catch (error) {
      alert('Pin durumu güncellenirken hata oluştu');
    }
  };

  const toggleLock = async (id: number, currentStatus: boolean) => {
    try {
      await api.put(`/admin/forum/${id}`, { is_locked: !currentStatus });
      fetchPosts();
    } catch (error) {
      alert('Kilit durumu güncellenirken hata oluştu');
    }
  };

  const openEditModal = (post: ForumPost) => {
    setEditingPost(post);
    setFormData({
      title: post.title,
      content: post.content,
      category_id: categories.find(c => c.name === post.category)?.id || 1,
      is_pinned: post.is_pinned,
      is_locked: post.is_locked,
    });
    setShowModal(true);
  };

  const filteredPosts = posts.filter(post =>
    post.title.toLowerCase().includes(search.toLowerCase()) ||
    post.content.toLowerCase().includes(search.toLowerCase())
  );

  if (loading && posts.length === 0) {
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
          <h1 className="text-2xl font-bold text-gray-900">💬 Forum Yönetimi</h1>
          <p className="text-gray-500">Toplam {total} gönderi</p>
        </div>
        <button
          onClick={() => {
            setEditingPost(null);
            setFormData({ title: '', content: '', category_id: 1, is_pinned: false, is_locked: false });
            setShowModal(true);
          }}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          Yeni Gönderi
        </button>
      </div>

      {/* Arama */}
      <div className="card p-4 mb-6">
        <div className="flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px] relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Forum gönderisi ara..."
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
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Kategori</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Yazar</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Durum</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Yanıt</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Görüntülenme</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tarih</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">İşlem</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredPosts.length === 0 ? (
                <tr>
                  <td colSpan={9} className="text-center py-8 text-gray-500">
                    <MessageCircle className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                    Henüz forum gönderisi yok
                  </td>
                </tr>
              ) : (
                filteredPosts.map((post) => (
                  <tr key={post.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 text-sm font-medium">{post.id}</td>
                    <td className="px-4 py-3">
                      <div className="font-medium text-gray-900">
                        {post.is_pinned && <Pin className="w-4 h-4 text-yellow-500 inline mr-1" />}
                        {post.title}
                      </div>
                      <div className="text-xs text-gray-500 truncate max-w-xs">{post.content}</div>
                    </td>
                    <td className="px-4 py-3 text-sm">
                      <span className="badge badge-info">{post.category || 'Genel'}</span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">{post.author || 'Bilinmiyor'}</td>
                    <td className="px-4 py-3">
                      <div className="flex flex-col gap-1">
                        {post.is_pinned ? (
                          <span className="badge badge-warning">📌 Sabit</span>
                        ) : (
                          <span className="badge badge-gray">Normal</span>
                        )}
                        {post.is_locked ? (
                          <span className="badge badge-danger">🔒 Kilitli</span>
                        ) : (
                          <span className="badge badge-success">🔓 Açık</span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-center">
                      <div className="flex items-center gap-1 justify-center">
                        <MessageCircle className="w-4 h-4 text-gray-400" />
                        <span>{post.reply_count || 0}</span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">{post.view_count}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">
                      {new Date(post.created_at).toLocaleDateString('tr-TR')}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-1 flex-wrap">
                        <button
                          onClick={() => navigate(`/forum/${post.id}`)}
                          className="text-blue-500 hover:text-blue-700 p-1"
                          title="Görüntüle"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => openEditModal(post)}
                          className="text-yellow-500 hover:text-yellow-700 p-1"
                          title="Düzenle"
                        >
                          <Edit className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => togglePin(post.id, post.is_pinned)}
                          className={`${post.is_pinned ? 'text-yellow-500 hover:text-yellow-700' : 'text-gray-400 hover:text-gray-600'} p-1`}
                          title={post.is_pinned ? 'Sabitlemeyi kaldır' : 'Sabitle'}
                        >
                          <Pin className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => toggleLock(post.id, post.is_locked)}
                          className={`${post.is_locked ? 'text-red-500 hover:text-red-700' : 'text-gray-400 hover:text-gray-600'} p-1`}
                          title={post.is_locked ? 'Kilidi aç' : 'Kilitle'}
                        >
                          {post.is_locked ? <Unlock className="w-4 h-4" /> : <Lock className="w-4 h-4" />}
                        </button>
                        <button
                          onClick={() => handleDelete(post.id, post.title)}
                          className="text-red-500 hover:text-red-700 p-1"
                          title="Sil"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full p-6 max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-bold">
                {editingPost ? '📝 Forum Gönderisi Düzenle' : '💬 Yeni Forum Gönderisi'}
              </h2>
              <button
                onClick={() => setShowModal(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {error && (
              <div className="bg-red-50 text-red-700 p-3 rounded-lg text-sm mb-4 border border-red-200">
                {error}
              </div>
            )}
            {success && (
              <div className="bg-green-50 text-green-700 p-3 rounded-lg text-sm mb-4 border border-green-200">
                {success}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Başlık <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  className="input-field"
                  required
                  maxLength={200}
                  placeholder="Gönderi başlığı..."
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  İçerik <span className="text-red-500">*</span>
                </label>
                <textarea
                  value={formData.content}
                  onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                  className="input-field"
                  rows={8}
                  required
                  placeholder="Gönderi içeriği..."
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Kategori
                </label>
                <select
                  value={formData.category_id}
                  onChange={(e) => setFormData({ ...formData, category_id: parseInt(e.target.value) })}
                  className="input-field"
                >
                  {categories.map((cat) => (
                    <option key={cat.id} value={cat.id}>{cat.name}</option>
                  ))}
                </select>
              </div>

              <div className="flex gap-6">
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={formData.is_pinned}
                    onChange={(e) => setFormData({ ...formData, is_pinned: e.target.checked })}
                    className="w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
                  />
                  <span className="text-sm font-medium text-gray-700">📌 Sabitle</span>
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={formData.is_locked}
                    onChange={(e) => setFormData({ ...formData, is_locked: e.target.checked })}
                    className="w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
                  />
                  <span className="text-sm font-medium text-gray-700">🔒 Kilitle</span>
                </label>
              </div>

              <div className="flex gap-3 pt-4 border-t">
                <button type="submit" disabled={loading} className="btn-primary flex-1">
                  {loading ? 'Kaydediliyor...' : (editingPost ? 'Güncelle' : 'Oluştur')}
                </button>
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn-outline"
                >
                  İptal
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
