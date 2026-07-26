import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Layout } from './components/Layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { Login } from './pages/Login';
import { Users } from './pages/Users';
import { UserDetail } from './pages/UserDetail';
import { CreateUser } from './pages/CreateUser';
import { News } from './pages/News';
import { NewsForm } from './pages/NewsForm';
import { Categories } from './pages/Categories';
import { Forum } from './pages/Forum';
import { Wallets } from './pages/Wallets';
import { Transactions } from './pages/Transactions';
import { Comments } from './pages/Comments';

function App() {
  const token = localStorage.getItem('admin_token');
  const user = localStorage.getItem('admin_user');
  let isAdmin = false;
  
  if (token && user) {
    try {
      const userData = JSON.parse(user);
      isAdmin = userData.is_admin === true;
    } catch {
      isAdmin = false;
    }
  }

  return (
    <Router>
      <Routes>
        <Route path="/admin/login" element={<Login />} />
        <Route
          path="/admin/*"
          element={
            isAdmin ? (
              <Layout>
                <Routes>
                  <Route path="dashboard" element={<Dashboard />} />
                  <Route path="users" element={<Users />} />
                  <Route path="users/create" element={<CreateUser />} />
                  <Route path="users/:id" element={<UserDetail />} />
                  <Route path="news" element={<News />} />
                  <Route path="news/create" element={<NewsForm />} />
                  <Route path="news/:id" element={<NewsForm />} />
                  <Route path="news/:id/edit" element={<NewsForm />} />
                  <Route path="categories" element={<Categories />} />
                  <Route path="forum" element={<Forum />} />
                  <Route path="wallets" element={<Wallets />} />
                  <Route path="transactions" element={<Transactions />} />
                  <Route path="comments" element={<Comments />} />
                  <Route path="*" element={<Navigate to="/admin/dashboard" replace />} />
                </Routes>
              </Layout>
            ) : (
              <Navigate to="/admin/login" replace />
            )
          }
        />
        <Route path="/" element={<Navigate to="/admin/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/admin/dashboard" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
