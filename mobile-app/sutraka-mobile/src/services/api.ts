import axios from 'axios';

// Base URLs for your services
const FABRIC_API_BASE = 'http://localhost:3000';
const AI_API_BASE = 'http://localhost:4000';

export interface Fabric {
  id: string;
  name: string;
  description?: string;
  images: string[];
  pricePerMeter: number;
  availableStock: number;
  material: string;
  tier: 'TIER_A' | 'TIER_B';
  supplierId: string;
  createdAt: string;
  updatedAt: string;
}

export interface Measurements {
  chest: number;
  waist: number;
  hips: number;
  shoulder_width: number;
  arm_length: number;
  height: number;
  confidence_score: number;
}

export interface PatternRecommendation {
  name: string;
  description: string;
  suitability: string;
  fabric_id: string;
}

class APIService {
  // Fabric Service APIs
  async getFabrics(): Promise<Fabric[]> {
    const response = await axios.get(`${FABRIC_API_BASE}/fabric`);
    return response.data;
  }

  async getTierAFabrics(): Promise<Fabric[]> {
    const response = await axios.get(`${FABRIC_API_BASE}/fabric/tier-a`);
    return response.data;
  }

  async getFabric(id: string): Promise<Fabric> {
    const response = await axios.get(`${FABRIC_API_BASE}/fabric/${id}`);
    return response.data;
  }

  async getDeliveryPromise(fabricId: string) {
    const response = await axios.get(`${FABRIC_API_BASE}/fabric/${fabricId}/delivery-promise`);
    return response.data;
  }

  // AI Service APIs
  async measureCustomer(): Promise<{
    success: boolean;
    measurements: Measurements;
    fit_recommendations: any;
    delivery_estimate: string;
    customer_id: string;
  }> {
    const response = await axios.post(`${AI_API_BASE}/measure/demo`, {});
    return response.data;
  }

  async getPatternRecommendations(customerId: string): Promise<{
    customer_id: string;
    recommended_patterns: PatternRecommendation[];
    measurements_summary: any;
  }> {
    const response = await axios.get(`${AI_API_BASE}/patterns/recommend/${customerId}`);
    return response.data;
  }

  // Photo upload (for future implementation)
  async uploadPhoto(photoBase64: string, customerId: string) {
    const response = await axios.post(`${AI_API_BASE}/measure/json`, {
      front_image: photoBase64,
      customer_id: customerId
    });
    return response.data;
  }
}

export const apiService = new APIService();
