import React from "react";
import ReactDOM from "react-dom/client";

function App() {
  return (
    <div style={{ padding: "2rem", fontFamily: "system-ui" }}>
      <h1>🌟 Sutraka Web Dashboard</h1>
      <p>Welcome to the Sutraka platform web dashboard!</p>
      <div style={{ marginTop: "2rem" }}>
        <h2>Services Status:</h2>
        <ul>
          <li>✅ Web Dashboard (Running on port 3001)</li>
          <li>🔄 Backend Services</li>
          <li>🔄 AI/ML Services</li>
        </ul>
      </div>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
