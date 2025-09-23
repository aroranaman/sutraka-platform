import { NestFactory } from "@nestjs/core";
import { FabricModule } from "./fabric.module";
import { DocumentBuilder, SwaggerModule } from "@nestjs/swagger";

async function bootstrap() {
  const app = await NestFactory.create(FabricModule);

  const config = new DocumentBuilder()
    .setTitle("Fabric Service API")
    .setDescription("API for managing the fabric catalog")
    .setVersion("1.0")
    .build();
  const document = SwaggerModule.createDocument(app, config);
  SwaggerModule.setup("api", app, document);

  await app.listen(4002);
}
bootstrap();
