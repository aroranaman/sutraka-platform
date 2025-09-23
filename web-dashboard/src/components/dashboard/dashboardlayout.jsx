import { Sidebar } from './sidebar.jsx';
import { Header } from './header.jsx';

export const DashboardLayout = ({ children }) => {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header />
        <main className="main-content">
          {children}
        </main>
      </div>
    </div>
  );
};