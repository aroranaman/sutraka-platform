import { StatsCards } from '../components/dashboard/StatsCards.jsx';
import { Card } from '../components/ui/card.jsx';
import { useAuth } from '../hooks/useAuth.js';

export const Dashboard = () => {
  const { user } = useAuth();

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Dashboard</h1>
        <p className="text-gray-600 mt-2">
          Welcome to your Sutraka fashion platform dashboard
        </p>
      </div>

      <StatsCards />

      <div className="grid grid-cols-2 gap-6">
        <Card>
          <h3 className="text-lg font-semibold mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50 transition">
              <div className="flex items-center space-x-3">
                <span className="text-2xl">🧵</span>
                <div>
                  <p className="font-medium">Browse Fabrics</p>
                  <p className="text-sm text-gray-600">Explore our fabric catalog</p>
                </div>
              </div>
            </button>
            
            <button className="w-full text-left p-3 rounded-lg border hover:bg-gray-50 transition">
              <div className="flex items-center space-x-3">
                <span className="text-2xl">📦</span>
                <div>
                  <p className="font-medium">Create Order</p>
                  <p className="text-sm text-gray-600">Start a new custom order</p>
                </div>
              </div>
            </button>
          </div>
        </Card>

        <Card>
          <h3 className="text-lg font-semibold mb-4">Your Account</h3>
          <div className="space-y-4">
            <div className="flex items-center space-x-3">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                <span className="text-blue-600 font-semibold text-lg">
                  {user?.firstName?.[0] || user?.username?.[0] || 'U'}
                </span>
              </div>
              <div>
                <p className="font-medium text-gray-800">
                  {user?.firstName ? `${user.firstName} ${user.lastName}` : user?.username}
                </p>
                <p className="text-sm text-gray-600">{user?.email}</p>
              </div>
            </div>
            
            <div className="border-t pt-4">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Account Type:</span>
                <span className="font-medium">{user?.role || 'Customer'}</span>
              </div>
              <div className="flex justify-between text-sm mt-2">
                <span className="text-gray-600">Member Since:</span>
                <span className="font-medium">
                  {user?.createdAt ? new Date(user.createdAt).toLocaleDateString() : 'Today'}
                </span>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};