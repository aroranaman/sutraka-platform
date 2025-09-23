const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const axios = require("axios");

const app = express();
const PORT = process.env.PORT || 8081;

// Middleware
app.use(helmet());
app.use(cors());
app.use(express.json());

// Health check
app.get("/", (req, res) => {
  res.json({
    service: "API Gateway",
    version: "1.0.0",
    status: "running",
    port: PORT,
    timestamp: new Date().toISOString(),
  });
});

app.get("/health", (req, res) => {
  res.json({ status: "healthy" });
});

// Service status endpoint
app.get("/services", async (req, res) => {
  const services = [
    { name: "User Service", url: "http://localhost:3010", port: 3010 },
    { name: "Fabric Service", url: "http://localhost:3012", port: 3012 },
    { name: "Order Service", url: "http://localhost:3013", port: 3013 },
    { name: "AI Service", url: "http://localhost:4000", port: 4000 },
  ];

  const statusChecks = services.map(async (service) => {
    try {
      const response = await axios.get(service.url, { timeout: 1000 });
      return { ...service, status: "healthy", response: response.data };
    } catch (error) {
      return { ...service, status: "unhealthy", error: error.message };
    }
  });

  try {
    const results = await Promise.all(statusChecks);
    res.json({ services: results, timestamp: new Date().toISOString() });
  } catch (error) {
    res
      .status(500)
      .json({ error: "Failed to check services", message: error.message });
  }
});

// Proxy routes
app.use("/users", (req, res) => {
  const userServiceUrl = `http://localhost:3010${req.path}`;
  axios({ method: req.method, url: userServiceUrl, data: req.body })
    .then((response) => res.json(response.data))
    .catch((error) => res.status(500).json({ error: error.message }));
});

app.use("/fabrics", (req, res) => {
  const fabricServiceUrl = `http://localhost:3012${req.path}`;
  axios({ method: req.method, url: fabricServiceUrl, data: req.body })
    .then((response) => res.json(response.data))
    .catch((error) => res.status(500).json({ error: error.message }));
});

app.use("/orders", (req, res) => {
  const orderServiceUrl = `http://localhost:3013${req.path}`;
  axios({ method: req.method, url: orderServiceUrl, data: req.body })
    .then((response) => res.json(response.data))
    .catch((error) => res.status(500).json({ error: error.message }));
});

app.use("/ai", (req, res) => {
  const aiServiceUrl = `http://localhost:4000${req.path}`;
  axios({ method: req.method, url: aiServiceUrl, data: req.body })
    .then((response) => res.json(response.data))
    .catch((error) => res.status(500).json({ error: error.message }));
});

app.listen(PORT, "0.0.0.0", () => {
  console.log(`🚪 API Gateway running on http://0.0.0.0:${PORT}`);
});
