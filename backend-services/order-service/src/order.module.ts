import { Module } from "@nestjs/common";
import { OrderController } from "./order/order.controller";
import { OrderService } from "./order/order.service";
import { PrismaModule } from "./prisma/prisma.module";
import { PrismaService } from "./prisma/prisma.service";

@Module({
  imports: [PrismaModule],
  controllers: [OrderController],
  providers: [OrderService, PrismaService],
})
export class OrderModule {}
