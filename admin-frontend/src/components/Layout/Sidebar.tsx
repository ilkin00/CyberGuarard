import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  Users, 
  Newspaper, 
  MessageSquare, 
  Wallet, 
  Coins,
  LogOut,
  Shield,
  FolderOpen,
  MessageCircle
} from 'lucide-react';

const navigation = [
  { name: 'Dashboard', href: '/admin/dashboard', icon: LayoutDashboard },
  { name: 'Kullanıcılar', href: '/admin/users', icon: Users },
  { name: 'Haberler', href: '/admin/news', icon: Newspaper },
  { name: 'Yorumlar', href: '/admin/comments', icon: MessageCircle },
  { name: 'Kategoriler', href: '/admin/categories', icon: FolderOpen },
  { name: 'Forum', href: '/admin/forum', icon: MessageSquare },
  { name: 'Cüzdanlar', href: '/admin/wallets', icon: Wallet },
  { name: 'İşlemler', href: '/admin/transactions', icon: Coins },
];

interface SidebarProps {
  onLogout: () => void;
}

export const Sidebar = ({ onLogout }: SidebarProps) => {
  return (
    <aside className="w-64 bg-gray-900 text-white flex flex-col min-h-screen fixed left-0 top-0 bottom-0 z-50">
      <div className="p-6 border-b border-gray-800">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
            <Shield className="w-6 h-6" />
          </div>
          <div>
            <div className="font-bold text-lg">CyberGuard</div>
            <div className="text-xs text-gray-400">Admin Panel</div>
          </div>
        </div>
      </div>
      
      <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
        {navigation.map((item) => (
          <NavLink
            key={item.name}
            to={item.href}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-300 hover:bg-gray-800 hover:text-white'
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            {item.name}
          </NavLink>
        ))}
      </nav>
      
      <div className="p-4 border-t border-gray-800">
        <button
          onClick={onLogout}
          className="flex items-center gap-3 w-full px-4 py-3 rounded-lg text-red-400 hover:bg-red-900/20 hover:text-red-300 transition-colors"
        >
          <LogOut className="w-5 h-5" />
          Çıkış Yap
        </button>
      </div>
    </aside>
  );
};
