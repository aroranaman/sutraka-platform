import { Injectable } from '@nestjs/common';

export enum FabricTier {
  TIER_A = 'TIER_A',
  TIER_B = 'TIER_B',
}

export interface Fabric {
  id: string;
  name: string;
  description?: string;
  images: string[];
  pricePerMeter: number;
  availableStock: number;
  material: string;
  tier: FabricTier;
  supplierId: string;
  createdAt: Date;
  updatedAt: Date;
}

@Injectable()
export class FabricService {
  // Sample data demonstrating FabricTier system
  private fabrics: Fabric[] = [
    {
      id: '1',
      name: 'Honeycomb Biomimicry Cotton',
      description: 'Inspired by bee honeycomb patterns',
      images: ['honeycomb-1.jpg'],
      pricePerMeter: 1200,
      availableStock: 50,
      material: 'Cotton Poplin',
      tier: FabricTier.TIER_A, // 7-day delivery
      supplierId: 'fabriclore-1',
      createdAt: new Date(),
      updatedAt: new Date(),
    },
    {
      id: '2', 
      name: 'Tree Rings Natural Cotton',
      description: 'Tree growth ring pattern in earth tones',
      images: ['tree-rings-1.jpg'],
      pricePerMeter: 1000,
      availableStock: 0, // Out of stock - needs to be ordered
      material: 'Natural Cotton',
      tier: FabricTier.TIER_B, // 15-21 day delivery
      supplierId: 'fabriclore-1',
      createdAt: new Date(),
      updatedAt: new Date(),
    },
    {
      id: '3',
      name: 'Wave Ripple Modal',
      description: 'Water ripple patterns for flowing garments',
      images: ['wave-ripple-1.jpg'],
      pricePerMeter: 1500,
      availableStock: 25,
      material: 'Modal Blend',
      tier: FabricTier.TIER_A, // Pre-stocked
      supplierId: 'fabriclore-1',
      createdAt: new Date(),
      updatedAt: new Date(),
    },
  ];

  async getFabrics(tier?: string): Promise<Fabric[]> {
    if (tier) {
      return this.fabrics.filter(fabric => fabric.tier === tier);
    }
    return this.fabrics;
  }

  async getTierAFabrics(): Promise<Fabric[]> {
    return this.fabrics.filter(fabric => fabric.tier === FabricTier.TIER_A);
  }

  async getTierBFabrics(): Promise<Fabric[]> {
    return this.fabrics.filter(fabric => fabric.tier === FabricTier.TIER_B);
  }

  async getFabric(id: string): Promise<Fabric | null> {
    return this.fabrics.find(fabric => fabric.id === id) || null;
  }

  async getDeliveryPromise(id: string): Promise<{
    fabricId: string;
    tier: FabricTier;
    deliveryDays: string;
    inStock: boolean;
  } | null> {
    const fabric = await this.getFabric(id);
    if (!fabric) return null;

    return {
      fabricId: id,
      tier: fabric.tier,
      deliveryDays: fabric.tier === FabricTier.TIER_A ? '7 days' : '15-21 days',
      inStock: fabric.availableStock > 0,
    };
  }
}
