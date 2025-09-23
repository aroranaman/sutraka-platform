import { Controller, Get, Param, Query } from '@nestjs/common';
import { FabricService } from './fabric.service';

@Controller('fabric')
export class FabricController {
  constructor(private readonly fabricService: FabricService) {}

  @Get()
  async getFabrics(@Query('tier') tier?: string) {
    return this.fabricService.getFabrics(tier);
  }

  @Get('tier-a')
  async getTierAFabrics() {
    return this.fabricService.getTierAFabrics();
  }

  @Get('tier-b')
  async getTierBFabrics() {
    return this.fabricService.getTierBFabrics();
  }

  @Get(':id')
  async getFabric(@Param('id') id: string) {
    return this.fabricService.getFabric(id);
  }

  @Get(':id/delivery-promise')
  async getDeliveryPromise(@Param('id') id: string) {
    return this.fabricService.getDeliveryPromise(id);
  }
}
