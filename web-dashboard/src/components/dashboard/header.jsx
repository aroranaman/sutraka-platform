import { useAuth } from '../../hooks/useAuth.js';

export const Header = () => {
  const { user } = useAuth();

  return (
    <header className="bg-white shadow-sm border-b px-6 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-gray-800">
            Welcome back, {user?.firstName || user?.username}!
          </h2>
          <p className="text-gray-600">Manage your fashion platform</p>
        </div>
        
        <div className="flex items-center space-x-4">
          <div className="text-right">
            <p className="text-sm text-gray-600">Last login</p>
            <p className="text-sm font-medium">Just now</p>
          </div>
          <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
            <span className="text-blue-600 font-semibold text-sm">
              {user?.firstName?.[0] || user?.username?.[0] || 'U'}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
};
