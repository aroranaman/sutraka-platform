export const AuthLayout = ({ children }) => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-blue-600">Sutraka</h1>
          <p className="text-gray-600 mt-2">AI-Powered Fashion Platform</p>
        </div>
        {children}
      </div>
    </div>
  );
};
