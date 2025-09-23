import { Module } from "@nestjs/common";
import { FabricController } from "./fabric/fabric.controller";
import { FabricService } from "./fabric/fabric.service";
import { PrismaModule } from "./prisma/prisma.module";
import { PrismaService } from "./prisma/prisma.service";

@Module({
  imports: [PrismaModule],
  controllers: [FabricController],
  providers: [FabricService, PrismaService],
})
export class FabricModule {}
