import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
} from 'react-native';

const MeasurementResultsScreen = ({ route, navigation }: any) => {
  const { measurements, fitRecommendations, deliveryEstimate, customerId } = route.params;

  const getSizeColor = (size: string) => {
    const colors: { [key: string]: string } = {
      'XS': '#FF5722',
      'S': '#FF9800', 
      'M': '#4CAF50',
      'L': '#2196F3',
      'XL': '#9C27B0',
    };
    return colors[size] || '#666';
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>🎯 Your Perfect Measurements</Text>
        <Text style={styles.subtitle}>AI Analysis Complete</Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>📏 Body Measurements</Text>
        
        <View style={styles.measurementRow}>
          <Text style={styles.measurementLabel}>Chest:</Text>
          <Text style={styles.measurementValue}>{measurements.chest}"</Text>
        </View>
        
        <View style={styles.measurementRow}>
          <Text style={styles.measurementLabel}>Waist:</Text>
          <Text style={styles.measurementValue}>{measurements.waist}"</Text>
        </View>
        
        <View style={styles.measurementRow}>
          <Text style={styles.measurementLabel}>Hips:</Text>
          <Text style={styles.measurementValue}>{measurements.hips}"</Text>
        </View>
        
        <View style={styles.measurementRow}>
          <Text style={styles.measurementLabel}>Shoulders:</Text>
          <Text style={styles.measurementValue}>{measurements.shoulder_width}"</Text>
        </View>
        
        <View style={styles.measurementRow}>
          <Text style={styles.measurementLabel}>Height:</Text>
          <Text style={styles.measurementValue}>{measurements.height}"</Text>
        </View>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>👔 Size Recommendation</Text>
        
        <View style={styles.sizeContainer}>
          <Text 
            style={[
              styles.sizeText, 
              { color: getSizeColor(fitRecommendations.recommended_size) }
            ]}
          >
            {fitRecommendations.recommended_size}
          </Text>
        </View>
        
        <Text style={styles.confidenceText}>
          Confidence: {Math.round(measurements.confidence_score * 100)}%
        </Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>🎨 Fit Analysis</Text>
        
        <View style={styles.analysisItem}>
          <Text style={styles.analysisLabel}>Body Type:</Text>
          <Text style={styles.analysisValue}>
            {fitRecommendations.fabric_recommendations?.flowing ? 'Flowing' : 'Structured'}
          </Text>
        </View>
        
        <View style={styles.analysisItem}>
          <Text style={styles.analysisLabel}>Fit Quality:</Text>
          <Text style={styles.analysisValue}>{fitRecommendations.chest_fit}</Text>
        </View>
        
        <View style={styles.analysisItem}>
          <Text style={styles.analysisLabel}>Delivery:</Text>
          <Text style={styles.analysisValue}>{deliveryEstimate}</Text>
        </View>
      </View>

      <TouchableOpacity
        style={styles.continueButton}
        onPress={() => navigation.navigate('PatternRecommendations', { customerId, measurements, fitRecommendations })}
      >
        <Text style={styles.continueButtonText}>🎨 See Perfect Patterns</Text>
      </TouchableOpacity>

      <TouchableOpacity
        style={styles.fabricButton}
        onPress={() => navigation.navigate('FabricCatalog', { customerId, measurements, fitRecommendations })}
      >
        <Text style={styles.continueButtonText}>🧬 Browse Fabrics</Text>
      </TouchableOpacity>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    alignItems: 'center',
    padding: 20,
    backgroundColor: '#4CAF50',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: 'white',
    opacity: 0.9,
  },
  card: {
    backgroundColor: 'white',
    margin: 20,
    padding: 20,
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  cardTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  measurementRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  measurementLabel: {
    fontSize: 16,
    color: '#666',
  },
  measurementValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  sizeContainer: {
    alignItems: 'center',
    paddingVertical: 20,
  },
  sizeText: {
    fontSize: 48,
    fontWeight: 'bold',
  },
  confidenceText: {
    textAlign: 'center',
    fontSize: 16,
    color: '#666',
  },
  analysisItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 8,
  },
  analysisLabel: {
    fontSize: 16,
    color: '#666',
  },
  analysisValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
  },
  continueButton: {
    backgroundColor: '#FF5722',
    marginHorizontal: 20,
    paddingVertical: 18,
    borderRadius: 12,
    marginBottom: 12,
  },
  fabricButton: {
    backgroundColor: '#2196F3',
    marginHorizontal: 20,
    paddingVertical: 18,
    borderRadius: 12,
    marginBottom: 20,
  },
  continueButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    textAlign: 'center',
  },
});

export default MeasurementResultsScreen;
