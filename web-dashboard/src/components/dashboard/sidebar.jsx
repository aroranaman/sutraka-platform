import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth.js';
import { clsx } from 'clsx';

const menuItems = [
  { name: 'Dashboard', path: '/', icon: '📊' },
  { name: 'Products', path: '/products', icon: '🧵' },
  { name: 'Profile', path: '/profile', icon: '👤' },
];

export const Sidebar = () => {
  const location = useLocation();
  const { user, logout } = useAuth();

  return (
    <div className="sidebar">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-blue-600">Sutraka</h1>
        <p className="text-gray-600 text-sm mt-1">Fashion Dashboard</p>
      </div>

      <div className="mb-8">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
            <span className="text-blue-600 font-semibold">
              {user?.firstName?.[0] || user?.username?.[0] || 'U'}
            </span>
          </div>
          <div>
            <p className="font-medium text-gray-800">
              {user?.firstName ? `${user.firstName} ${user.lastName}` : user?.username}
            </p>
            <p className="text-sm text-gray-600">{user?.role || 'Customer'}</p>
          </div>
        </div>
      </div>

      <nav className="space-y-2">
        {menuItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={clsx(
              'flex items-center space-x-3 px-3 py-2 rounded-lg transition',
              location.pathname === item.path
                ? 'bg-blue-100 text-blue-600'
                : 'text-gray-600 hover:bg-gray-100'
            )}
          >
            <span>{item.icon}</span>
            <span>{item.name}</span>
          </Link>
        ))}
      </nav>

      <div className="mt-auto pt-8">
        <button
          onClick={logout}
          className="flex items-center space-x-3 px-3 py-2 text-gray-600 hover:text-red-600 transition"
        >
          <span>🚪</span>
          <span>Logout</span>
        </button>
      </div>
    </div>
  );
};
