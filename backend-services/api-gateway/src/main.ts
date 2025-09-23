import { NestFactory } from "@nestjs/core";
import { AppModule } from "./app.controller";

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // Enable CORS
  app.enableCors();

  await app.listen(8081); // Changed to avoid pgAdmin conflict
  console.log("🚪 API Gateway running on http://0.0.0.0:8081");
}
bootstrap();
