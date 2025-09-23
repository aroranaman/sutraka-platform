import { Controller, Get } from "@nestjs/common";

@Controller()
export class AppController {
  @Get()
  getStatus() {
    return {
      service: "API Gateway",
      version: "1.0.0",
      status: "running",
      port: 8081,
      timestamp: new Date().toISOString(),
    };
  }

  @Get("health")
  getHealth() {
    return { status: "healthy" };
  }

  @Get("services")
  getServices() {
    return {
      services: [
        { name: "User Service", port: 3010, status: "running" },
        { name: "Fabric Service", port: 3012, status: "running" },
        { name: "Order Service", port: 3013, status: "running" },
        { name: "AI Service", port: 4000, status: "running" },
      ],
    };
  }
}
