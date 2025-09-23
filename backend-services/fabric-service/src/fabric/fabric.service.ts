import { Injectable } from "@nestjs/common";
import { PrismaService } from "../prisma/prisma.service";

@Injectable()
export class FabricService {
  constructor(private prisma: PrismaService) {}

  async create(data: any) {
    // Placeholder for actual logic
    return this.prisma.fabric.create({ data });
  }

  async findOne(id: string) {
    // Placeholder for actual logic
    return this.prisma.fabric.findUnique({ where: { id } });
  }
}
