import { useState, useEffect } from 'react';
import { Search, Trash2, Eye, MessageSquare, User, Calendar, Filter } from 'lucide-react';
import api from '../services/api';

interface Comment {
  id: number;
  content: string;
  like_count: number;
  created_at: string;
  user: {
    id: number;
    username: string;
    full_name: string;
  };
  news: {
    id: number;
    title: string;
  };
  parent_id: number | null;
  replies?: Comment[];
}

export const Comments = () => {
  const [comments, setComments] = useState<Comment[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [total, setTotal] = useState(0);
  const [stats, setStats] = useState({
    total_comments: 0,
    total_likes: 0,
    total_replies: 0
  });

  useEffect(() => {
    fetchComments();
  }, []);

  const fetchComments = async () => {
    try {
      // Tüm haberlerin yorumlarını topla
      const newsResponse = await api.get('/admin/news');
      const newsList = newsResponse.data.news || [];
      
      let allComments: Comment[] = [];
      let totalLikes = 0;
      let totalReplies = 0;

      for (const news of newsList) {
        try {
          const response = await api.get(`/api/news/${news.id}/comments`);
          const comments = response.data || [];
          allComments = [...allComments, ...comments.map((c: any) => ({
            ...c,
            news: { id: news.id, title: news.title }
          }))];
          
          // İstatistikleri hesapla
          comments.forEach((c: any) => {
            totalLikes += c.like_count || 0;
            if (c.replies) {
              totalReplies += c.replies.length;
            }
          });
        } catch (error) {
          console.error(`Comments error for news ${news.id}:`, error);
        }
      }

      setComments(allComments);
      setTotal(allComments.length);
      setStats({
        total_comments: allComments.length,
        total_likes: totalLikes,
        total_replies: totalReplies
      });
    } catch (error) {
      console.error('Fetch comments error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Bu yorumu silmek istediğinize emin misiniz?')) return;
    
    try {
      await api.delete(`/api/news/comments/${id}`);
      fetchComments();
    } catch (error) {
      alert('Yorum silinirken hata oluştu');
    }
  };

  const filteredComments = comments.filter(comment =>
    comment.content?.toLowerCase().includes(search.toLowerCase()) ||
    comment.user?.username?.toLowerCase().includes(search.toLowerCase()) ||
    comment.news?.title?.toLowerCase().includes(search.toLowerCase())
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
          <h1 className="text-2xl font-bold text-gray-900">💬 Yorum Yönetimi</h1>
          <p className="text-gray-500">Toplam {total} yorum</p>
        </div>
      </div>

      {/* İstatistik Kartları */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
        <div className="stat-card border-l-4 border-blue-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Yorum</div>
              <div className="stat-number">{stats.total_comments}</div>
            </div>
            <div className="stat-icon text-blue-500"><MessageSquare className="w-8 h-8" /></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-green-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Beğeni</div>
              <div className="stat-number">{stats.total_likes}</div>
            </div>
            <div className="stat-icon text-green-500"><span className="text-2xl">❤️</span></div>
          </div>
        </div>
        <div className="stat-card border-l-4 border-purple-500">
          <div className="flex justify-between items-start">
            <div>
              <div className="stat-label">Toplam Yanıt</div>
              <div className="stat-number">{stats.total_replies}</div>
            </div>
            <div className="stat-icon text-purple-500"><span className="text-2xl">↩️</span></div>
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
              placeholder="Yorum, kullanıcı veya haber ara..."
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
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Yorum</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Kullanıcı</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Haber</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Beğeni</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tarih</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">İşlem</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredComments.length === 0 ? (
                <tr>
                  <td colSpan={7} className="text-center py-8 text-gray-500">
                    <MessageSquare className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                    Henüz yorum bulunmuyor
                  </td>
                </tr>
              ) : (
                filteredComments.map((comment) => (
                  <tr key={comment.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 text-sm font-medium">{comment.id}</td>
                    <td className="px-4 py-3">
                      <div className="max-w-xs">
                        <div className="text-sm text-gray-900 break-words">
                          {comment.content?.length > 100 
                            ? comment.content.substring(0, 100) + '...' 
                            : comment.content}
                        </div>
                        {comment.parent_id && (
                          <span className="text-xs text-purple-500">↩️ Yanıt</span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="text-sm font-medium text-gray-900">
                        {comment.user?.username || 'Bilinmiyor'}
                      </div>
                      <div className="text-xs text-gray-500">
                        {comment.user?.full_name || ''}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="text-sm text-gray-600 max-w-xs truncate">
                        {comment.news?.title || 'Haber silinmiş'}
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-center">
                      <div className="flex items-center gap-1 justify-center">
                        <span className="text-red-500">❤️</span>
                        <span>{comment.like_count || 0}</span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-500">
                      {new Date(comment.created_at).toLocaleString('tr-TR')}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-1">
                        <button
                          onClick={() => window.location.href = `/admin/news/${comment.news?.id}`}
                          className="text-blue-500 hover:text-blue-700 p-1"
                          title="Haberi Görüntüle"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleDelete(comment.id)}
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
    </div>
  );
};
