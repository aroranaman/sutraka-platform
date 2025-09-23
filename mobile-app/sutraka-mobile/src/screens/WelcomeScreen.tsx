import React from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Image,
} from 'react-native';

const WelcomeScreen = ({ navigation }: any) => {
  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>🎯 Sutraka</Text>
        <Text style={styles.subtitle}>AI-Powered Perfect Fit Fashion</Text>
      </View>

      <View style={styles.features}>
        <View style={styles.feature}>
          <Text style={styles.featureIcon}>🤖</Text>
          <Text style={styles.featureTitle}>AI Measurement</Text>
          <Text style={styles.featureDesc}>
            Advanced AI analyzes your photos for perfect body measurements
          </Text>
        </View>

        <View style={styles.feature}>
          <Text style={styles.featureIcon}>🧬</Text>
          <Text style={styles.featureTitle}>Biomimicry Patterns</Text>
          <Text style={styles.featureDesc}>
            Nature-inspired designs: Honeycomb, Tree Rings, Wave Ripples
          </Text>
        </View>

        <View style={styles.feature}>
          <Text style={styles.featureIcon}>⚡</Text>
          <Text style={styles.featureTitle}>Fast Delivery</Text>
          <Text style={styles.featureDesc}>
            Tier-A fabrics delivered in 7 days, guaranteed perfect fit
          </Text>
        </View>
      </View>

      <TouchableOpacity
        style={styles.startButton}
        onPress={() => navigation.navigate('PhotoCapture')}
      >
        <Text style={styles.startButtonText}>Start Your Perfect Fit Journey</Text>
      </TouchableOpacity>

      <View style={styles.info}>
        <Text style={styles.infoText}>
          🎯 Get custom-fitted clothing with AI precision
        </Text>
        <Text style={styles.infoText}>
          🌿 Choose from unique biomimicry patterns
        </Text>
        <Text style={styles.infoText}>
          ⚡ Fast delivery from our Moradabad facility
        </Text>
      </View>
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
    paddingVertical: 40,
    backgroundColor: '#2196F3',
  },
  title: {
    fontSize: 36,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 18,
    color: 'white',
    opacity: 0.9,
  },
  features: {
    padding: 20,
  },
  feature: {
    backgroundColor: 'white',
    padding: 20,
    marginBottom: 15,
    borderRadius: 12,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  featureIcon: {
    fontSize: 40,
    marginBottom: 10,
  },
  featureTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 8,
  },
  featureDesc: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
  },
  startButton: {
    backgroundColor: '#4CAF50',
    marginHorizontal: 20,
    paddingVertical: 18,
    borderRadius: 12,
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 3 },
    shadowOpacity: 0.2,
    shadowRadius: 6,
    elevation: 5,
  },
  startButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    textAlign: 'center',
  },
  info: {
    padding: 20,
    paddingTop: 0,
  },
  infoText: {
    fontSize: 16,
    color: '#555',
    marginBottom: 8,
  },
});

export default WelcomeScreen;
