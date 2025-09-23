import React, { useState, useRef, useCallback, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert, ActivityIndicator, TextInput, Modal } from 'react-native';
import { StatusBar } from 'expo-status-bar';

// Mock product data - you can replace this with your actual product catalog
const PRODUCT_CATEGORIES = {
  'T-Shirts': [
    { id: 'tshirt-1', name: 'Classic Cotton T-Shirt', price: 299, image: '👕', sizes: ['XS', 'S', 'M', 'L', 'XL', 'XXL'] },
    { id: 'tshirt-2', name: 'Premium Polo Shirt', price: 599, image: '👔', sizes: ['XS', 'S', 'M', 'L', 'XL', 'XXL'] },
    { id: 'tshirt-3', name: 'V-Neck Casual Tee', price: 399, image: '👕', sizes: ['XS', 'S', 'M', 'L', 'XL', 'XXL'] },
  ],
  'Shirts': [
    { id: 'shirt-1', name: 'Formal White Shirt', price: 899, image: '👔', sizes: ['XS', 'S', 'M', 'L', 'XL', 'XXL'] },
    { id: 'shirt-2', name: 'Casual Check Shirt', price: 799, image: '👔', sizes: ['XS', 'S', 'M', 'L', 'XL', 'XXL'] },
    { id: 'shirt-3', name: 'Denim Casual Shirt', price: 999, image: '👔', sizes: ['XS', 'S', 'M', 'L', 'XL', 'XXL'] },
  ],
  'Pants': [
    { id: 'pants-1', name: 'Formal Trousers', price: 1299, image: '👖', sizes: ['28', '30', '32', '34', '36', '38', '40'] },
    { id: 'pants-2', name: 'Casual Chinos', price: 899, image: '👖', sizes: ['28', '30', '32', '34', '36', '38', '40'] },
    { id: 'pants-3', name: 'Comfortable Jeans', price: 1199, image: '👖', sizes: ['28', '30', '32', '34', '36', '38', '40'] },
  ]
};

export default function App() {
  const [currentScreen, setCurrentScreen] = useState('welcome');
  const [customerData, setCustomerData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [uploadedPhotos, setUploadedPhotos] = useState<any[]>([]);
  const [userHeight, setUserHeight] = useState('');
  const [error, setError] = useState<string>('');
  const [showGuidelines, setShowGuidelines] = useState(false);
  const [showCamera, setShowCamera] = useState(false);
  const [captureMethod, setCaptureMethod] = useState<'camera' | 'upload'>('upload');
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [isMobile, setIsMobile] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState('T-Shirts');
  const [cart, setCart] = useState<any[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvas>(null);

  const API_BASE = 'http://192.168.1.9:4000';

  // Detect if user is on mobile device
  useEffect(() => {
    const checkMobile = () => {
      const userAgent = navigator.userAgent || navigator.vendor || (window as any).opera;
      const mobile = /Mobile|iP(hone|od|ad)|Android|BlackBerry|IEMobile|Kindle|NetFront|Silk-Accelerated|(hpw|web)OS|Fennec|Minimo|Opera M(obi|ini)|Blazer|Dolfin|Dolphin|Skyfire|Zune/.test(userAgent);
      setIsMobile(mobile);
      console.log('📱 Device type:', mobile ? 'Mobile' : 'Desktop');
    };
    checkMobile();
  }, []);

  const processPhotos = async (photoFiles?: File[]) => {
    setLoading(true);
    setError('');
    
    try {
      console.log('🔄 Starting photo processing...');
      
      let response;
      
      if (photoFiles && photoFiles.length > 0) {
        console.log('📸 Processing photo with height:', userHeight);
        const file = photoFiles[0];
        const formData = new FormData();
        formData.append('file', file);
        
        if (userHeight && parseFloat(userHeight) > 0) {
          formData.append('height', userHeight);
        }
        
        response = await fetch(`${API_BASE}/measure/upload`, {
          method: 'POST',
          body: formData
        });
      } else {
        console.log('🧪 Running demo...');
        response = await fetch(`${API_BASE}/measure/demo`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
      }

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.success) {
        setCustomerData(data);
        setCurrentScreen('results');
        
        const chest = data.measurements?.chest || 0;
        const size = data.size_recommendation?.size || 'Unknown';
        const heightUsed = data.height_info?.height_used;
        const heightSource = data.height_info?.height_source;
        
        Alert.alert(
          '✨ Perfect Fit Found!', 
          `Your measurements analyzed!\n\n👤 Height used: ${heightUsed}\" (${heightSource})\n📐 Chest: ${chest.toFixed(1)}\"\n👔 Size: ${size}\n\nReady to shop for clothes!`
        );
      } else {
        setError(data.error || 'Processing failed');
        Alert.alert('Processing Failed', data.error || 'Please try again');
      }
      
    } catch (error) {
      console.error('❌ Processing error:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      setError(`Connection failed: ${errorMessage}`);
      
      Alert.alert(
        'Connection Error', 
        `Cannot connect to AI service.\n\nError: ${errorMessage}`
      );
    } finally {
      setLoading(false);
    }
  };

  // ... [Keep all the existing camera and file upload functions] ...
  const handleFileUpload = (event: any) => {
    const files = Array.from(event.target.files) as File[];
    if (files.length === 0) return;
    
    console.log('📁 File selected:', files[0].name);
    setUploadedPhotos(files);
    
    if (!userHeight) {
      Alert.alert(
        '👤 Height for Better Accuracy',
        'Enter your height for more accurate measurements, or continue with average calibration.',
        [
          { text: 'Skip (Use Average)', onPress: () => processPhotos(files) },
          { text: 'Enter Height', onPress: () => {} }
        ]
      );
    } else {
      processPhotos(files);
    }
  };

  const showCameraGuidelines = () => {
    setCaptureMethod('camera');
    setShowGuidelines(true);
  };

  const showUploadGuidelines = () => {
    setCaptureMethod('upload');
    setShowGuidelines(true);
  };

  const startCamera = async () => {
    setShowGuidelines(false);
    
    try {
      console.log('📸 Requesting camera access on:', isMobile ? 'Mobile' : 'Desktop');
      
      const constraints = {
        video: {
          width: { ideal: isMobile ? 720 : 1280 },
          height: { ideal: isMobile ? 1280 : 1920 },
          facingMode: isMobile ? { ideal: 'environment' } : 'user',
          aspectRatio: { ideal: isMobile ? 0.5625 : 0.75 }
        },
        audio: false
      };
      
      const mediaStream = await navigator.mediaDevices.getUserMedia(constraints);
      
      console.log('✅ Camera access granted');
      setStream(mediaStream);
      setShowCamera(true);
      
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
        videoRef.current.setAttribute('playsinline', 'true');
        videoRef.current.setAttribute('muted', 'true');
        videoRef.current.play();
      }
      
    } catch (error) {
      console.error('❌ Camera access error:', error);
      
      let errorMessage = 'Camera access denied or not available.';
      let troubleshootingTips = '';
      
      if (error instanceof Error) {
        if (error.name === 'NotAllowedError') {
          errorMessage = 'Camera permission denied.';
          troubleshootingTips = isMobile 
            ? '\n\nOn iPhone:\n• Allow camera in Safari settings\n• Try refreshing the page\n• Check if another app is using camera'
            : '\n\nPlease allow camera access and try again.';
        } else if (error.name === 'NotFoundError') {
          errorMessage = 'No camera found on this device.';
        } else if (error.name === 'NotSupportedError') {
          errorMessage = 'Camera not supported in this browser.';
          troubleshootingTips = isMobile 
            ? '\n\nTry opening in Safari or Chrome mobile browser.'
            : '\n\nTry using Chrome, Firefox, or Safari.';
        }
      }
      
      Alert.alert(
        '📸 Camera Access Failed',
        errorMessage + troubleshootingTips + '\n\nYou can still upload a photo instead!',
        [
          { text: 'Upload Photo Instead', onPress: startUpload },
          { text: 'Try Again', onPress: startCamera },
          { text: 'Cancel', onPress: () => {} }
        ]
      );
    }
  };

  const capturePhoto = useCallback(() => {
    if (!videoRef.current || !canvasRef.current) return;
    
    const video = videoRef.current;
    const canvas = canvasRef.current;
    const context = canvas.getContext('2d');
    
    if (!context) return;
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    canvas.toBlob((blob) => {
      if (blob) {
        const timestamp = Date.now();
        const deviceType = isMobile ? 'mobile' : 'desktop';
        const file = new File([blob], `camera-capture-${deviceType}-${timestamp}.jpg`, { type: 'image/jpeg' });
        setUploadedPhotos([file]);
        stopCamera();
        setShowCamera(false);
        
        console.log('📸 Photo captured:', file.name, `${canvas.width}x${canvas.height}`);
        
        if (!userHeight) {
          Alert.alert(
            '👤 Height for Better Accuracy',
            'Enter your height for more accurate measurements, or continue with average calibration.',
            [
              { text: 'Skip (Use Average)', onPress: () => processPhotos([file]) },
              { text: 'Enter Height', onPress: () => {} }
            ]
          );
        } else {
          processPhotos([file]);
        }
      }
    }, 'image/jpeg', 0.9);
  }, [userHeight, isMobile]);

  const stopCamera = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(track => {
        track.stop();
        console.log('🛑 Stopped camera track:', track.kind);
      });
      setStream(null);
    }
    setShowCamera(false);
  }, [stream]);

  const startUpload = () => {
    setShowGuidelines(false);
    if (fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  const addToCart = (product: any, size: string) => {
    const cartItem = {
      ...product,
      selectedSize: size,
      recommendedSize: customerData?.size_recommendation?.size,
      isRecommendedSize: size === customerData?.size_recommendation?.size,
      timestamp: Date.now()
    };
    
    setCart(prevCart => [...prevCart, cartItem]);
    
    Alert.alert(
      '🛒 Added to Cart!',
      `${product.name} (Size ${size}) added to your cart.\n\n${cartItem.isRecommendedSize ? '✅ This is your recommended size!' : '⚠️ This is not your recommended size (' + cartItem.recommendedSize + ')'}`,
      [
        { text: 'Continue Shopping', onPress: () => {} },
        { text: 'View Cart', onPress: () => setCurrentScreen('cart') }
      ]
    );
  };

  const removeFromCart = (index: number) => {
    setCart(prevCart => prevCart.filter((_, i) => i !== index));
  };

  const resetApp = () => {
    setCurrentScreen('welcome');
    setUploadedPhotos([]);
    setCustomerData(null);
    setLoading(false);
    setError('');
    setCart([]);
    stopCamera();
  };

  const validateHeight = (height: string): boolean => {
    const heightNum = parseFloat(height);
    return !isNaN(heightNum) && heightNum >= 48 && heightNum <= 84;
  };

  // [Keep existing Modal Components - GuidelinesModal and CameraModal] ...
  const GuidelinesModal = () => (
    <Modal
      visible={showGuidelines}
      animationType="slide"
      presentationStyle={isMobile ? "pageSheet" : "pageSheet"}
      onRequestClose={() => setShowGuidelines(false)}
    >
      <View style={styles.modalContainer}>
        <View style={styles.modalHeader}>
          <Text style={styles.modalTitle}>
            📸 {captureMethod === 'camera' ? 'Camera' : 'Photo Upload'} Guidelines
          </Text>
          <TouchableOpacity 
            onPress={() => setShowGuidelines(false)}
            style={styles.closeButton}
          >
            <Text style={styles.closeButtonText}>✕</Text>
          </TouchableOpacity>
        </View>

        <ScrollView style={styles.modalContent}>
          {isMobile && captureMethod === 'camera' && (
            <View style={styles.mobileNotice}>
              <Text style={styles.mobileNoticeTitle}>📱 iPhone Camera Tips</Text>
              <Text style={styles.mobileNoticeText}>
                • Allow camera access when prompted{'\n'}
                • Use back camera (automatically selected){'\n'}
                • Keep phone steady while capturing{'\n'}
                • Good WiFi connection recommended
              </Text>
            </View>
          )}

          <View style={styles.guidelineSection}>
            <Text style={styles.guidelineTitle}>📏 Photo Setup</Text>
            <View style={styles.guidelineItem}>
              <Text style={styles.guidelineIcon}>📐</Text>
              <View style={styles.guidelineTextContainer}>
                <Text style={styles.guidelineText}>Distance: 6-8 feet from camera</Text>
                <Text style={styles.guidelineSubtext}>
                  {isMobile ? 'Have someone take the photo or use a tripod/phone stand' : 'Full body should be visible with some space around'}
                </Text>
              </View>
            </View>
            
            <View style={styles.guidelineItem}>
              <Text style={styles.guidelineIcon}>💡</Text>
              <View style={styles.guidelineTextContainer}>
                <Text style={styles.guidelineText}>Good, even lighting</Text>
                <Text style={styles.guidelineSubtext}>
                  {isMobile ? 'Natural daylight works best - avoid camera flash' : 'Avoid shadows, harsh sunlight, or dim lighting'}
                </Text>
              </View>
            </View>

            <View style={styles.guidelineItem}>
              <Text style={styles.guidelineIcon}>📱</Text>
              <View style={styles.guidelineTextContainer}>
                <Text style={styles.guidelineText}>Hold phone vertically (portrait mode)</Text>
                <Text style={styles.guidelineSubtext}>Landscape photos won't work as well</Text>
              </View>
            </View>
          </View>

          <View style={styles.accuracySection}>
            <Text style={styles.accuracyTitle}>🎯 Expected Accuracy</Text>
            <Text style={styles.accuracyText}>
              Following these guidelines gives you <Text style={styles.accuracyHighlight}>97%+ accuracy</Text> in measurements and perfect size recommendations!
            </Text>
          </View>
        </ScrollView>

        <View style={styles.modalFooter}>
          <TouchableOpacity 
            style={[styles.modalButton, styles.secondaryButton]}
            onPress={() => setShowGuidelines(false)}
          >
            <Text style={styles.secondaryButtonText}>Cancel</Text>
          </TouchableOpacity>
          
          <TouchableOpacity 
            style={[styles.modalButton, styles.primaryModalButton]}
            onPress={captureMethod === 'camera' ? startCamera : startUpload}
          >
            <Text style={styles.primaryButtonText}>
              {captureMethod === 'camera' ? '📸 Open Camera' : '📁 Choose Photo'}
            </Text>
          </TouchableOpacity>
        </View>
      </View>
    </Modal>
  );

  const CameraModal = () => (
    <Modal
      visible={showCamera}
      animationType="slide"
      presentationStyle="fullScreen"
      onRequestClose={stopCamera}
    >
      <View style={styles.cameraContainer}>
        <View style={styles.cameraHeader}>
          <TouchableOpacity onPress={stopCamera} style={styles.cameraCloseButton}>
            <Text style={styles.cameraCloseText}>✕ Close</Text>
          </TouchableOpacity>
          <Text style={styles.cameraTitle}>Take Your Photo</Text>
          <View style={styles.cameraPlaceholder} />
        </View>

        <View style={styles.cameraViewContainer}>
          <video
            ref={videoRef}
            style={[styles.cameraView, isMobile && styles.mobileCamera]}
            autoPlay
            playsInline
            muted
          />
          
          <View style={[styles.cameraOverlay, isMobile && styles.mobileCameraOverlay]}>
            <Text style={styles.cameraInstructions}>
              {isMobile 
                ? "📐 Stand 6-8 feet away\n🧍 Face the camera\n💡 Good lighting\n🤳 Have someone help or use a stand"
                : "📐 Stand 6-8 feet away\n🧍 Face the camera\n💡 Make sure lighting is good"
              }
            </Text>
          </View>
        </View>

        <View style={[styles.cameraControls, isMobile && styles.mobileCameraControls]}>
          <TouchableOpacity 
            style={[styles.captureButton, isMobile && styles.mobileCaptureButton]}
            onPress={capturePhoto}
          >
            <View style={styles.captureButtonInner}>
              <Text style={styles.captureButtonText}>📸</Text>
            </View>
          </TouchableOpacity>
        </View>

        <canvas
          ref={canvasRef}
          style={{ display: 'none' }}
        />
      </View>
    </Modal>
  );

  const WelcomeScreen = () => (
    <ScrollView style={styles.container}>
      <View style={styles.heroSection}>
        <View style={styles.heroContent}>
          <Text style={styles.heroTitle}>Find clothes that fit you perfectly</Text>
          <Text style={styles.heroSubtitle}>
            AI-powered measurements calibrated to your exact height
          </Text>
          {isMobile && (
            <Text style={styles.mobileSubtitle}>
              📱 Optimized for iPhone camera capture
            </Text>
          )}
        </View>
      </View>

      <View style={styles.heightSection}>
        <Text style={styles.heightTitle}>👤 Your Height (Optional)</Text>
        <Text style={styles.heightSubtitle}>For more accurate measurements</Text>
        
        <View style={styles.heightInputContainer}>
          <TextInput
            style={[
              styles.heightInput,
              userHeight && !validateHeight(userHeight) && styles.heightInputError
            ]}
            placeholder="68.5"
            value={userHeight}
            onChangeText={setUserHeight}
            keyboardType="decimal-pad"
            maxLength={5}
          />
          <Text style={styles.heightUnit}>inches</Text>
        </View>
        
        {userHeight && !validateHeight(userHeight) && (
          <Text style={styles.heightError}>Height must be between 48-84 inches</Text>
        )}
        
        {userHeight && validateHeight(userHeight) && (
          <Text style={styles.heightValid}>✅ Height calibration will be applied!</Text>
        )}
        
        <Text style={styles.heightExamples}>
          Examples: 5'6" = 66", 5'8" = 68", 6'0" = 72"
        </Text>
      </View>

      <View style={styles.featuresSection}>
        <View style={styles.featureCard}>
          <View style={styles.featureIcon}>
            <Text style={styles.featureIconText}>📸</Text>
          </View>
          <Text style={styles.featureTitle}>
            {isMobile ? 'iPhone Camera Capture' : 'Live Camera Capture'}
          </Text>
          <Text style={styles.featureDescription}>
            {isMobile 
              ? 'Optimized for iPhone with back camera support'
              : 'Use your device camera for instant photo capture'
            }
          </Text>
        </View>

        <View style={styles.featureCard}>
          <View style={styles.featureIcon}>
            <Text style={styles.featureIconText}>👔</Text>
          </View>
          <Text style={styles.featureTitle}>Perfect Size Match</Text>
          <Text style={styles.featureDescription}>
            Get your exact size and shop for clothes that fit perfectly
          </Text>
        </View>
      </View>

      <View style={styles.ctaSection}>
        <TouchableOpacity style={styles.primaryButton} onPress={() => setCurrentScreen('capture')}>
          <Text style={styles.primaryButtonText}>
            {userHeight && validateHeight(userHeight) 
              ? `Get Perfect Fit (${userHeight}\")` 
              : 'Get Your Perfect Fit'
            }
          </Text>
        </TouchableOpacity>
        <Text style={styles.ctaSubtext}>
          {userHeight && validateHeight(userHeight) 
            ? 'Height-calibrated measurements' 
            : 'Takes less than 30 seconds'
          }
        </Text>
        
        <TouchableOpacity 
          style={[styles.primaryButton, styles.demoButton]} 
          onPress={() => processPhotos()}
        >
          <Text style={styles.primaryButtonText}>Try Demo First</Text>
        </TouchableOpacity>
      </View>

      <GuidelinesModal />
      <CameraModal />
    </ScrollView>
  );

  const CaptureScreen = () => (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => setCurrentScreen('welcome')} style={styles.backButton}>
          <Text style={styles.backButtonText}>← Back</Text>
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Take Your Photo</Text>
        <View style={styles.headerPlaceholder} />
      </View>

      {userHeight && validateHeight(userHeight) && (
        <View style={styles.heightDisplay}>
          <Text style={styles.heightDisplayText}>👤 Your Height: {userHeight}\"</Text>
          <Text style={styles.heightDisplaySubtext}>Measurements will be calibrated to your height</Text>
        </View>
      )}

      <ScrollView style={styles.captureContent}>
        <View style={styles.instructionsCard}>
          <Text style={styles.instructionsTitle}>Choose your method:</Text>
          <Text style={styles.instructionsSubtitle}>
            {isMobile 
              ? 'Camera method works great on iPhone! Guidelines will show before capture.'
              : 'Both methods show guidelines before capturing'
            }
          </Text>
        </View>

        <View style={styles.captureOptions}>
          <TouchableOpacity 
            style={styles.captureOption}
            onPress={showCameraGuidelines}
            disabled={loading}
          >
            <Text style={styles.captureOptionIcon}>📸</Text>
            <Text style={styles.captureOptionTitle}>
              {isMobile ? 'Use iPhone Camera' : 'Use Camera'}
            </Text>
            <Text style={styles.captureOptionDesc}>
              {isMobile 
                ? 'Live camera capture with iPhone back camera'
                : 'Live camera capture with real-time preview'
              }
            </Text>
            <View style={styles.captureOptionBadge}>
              <Text style={styles.captureOptionBadgeText}>Recommended</Text>
            </View>
          </TouchableOpacity>

          <TouchableOpacity 
            style={styles.captureOption}
            onPress={showUploadGuidelines}
            disabled={loading}
          >
            <Text style={styles.captureOptionIcon}>📁</Text>
            <Text style={styles.captureOptionTitle}>Upload Photo</Text>
            <Text style={styles.captureOptionDesc}>Choose existing photo from your device</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.uploadArea}>
          {error ? (
            <View style={styles.errorState}>
              <Text style={styles.errorIcon}>❌</Text>
              <Text style={styles.errorTitle}>Connection Failed</Text>
              <Text style={styles.errorText}>{error}</Text>
              <TouchableOpacity 
                style={styles.retryButton} 
                onPress={() => processPhotos(uploadedPhotos)}
              >
                <Text style={styles.retryButtonText}>Try Again</Text>
              </TouchableOpacity>
              <TouchableOpacity 
                style={styles.resetButton} 
                onPress={resetApp}
              >
                <Text style={styles.resetButtonText}>Start Over</Text>
              </TouchableOpacity>
            </View>
          ) : loading ? (
            <View style={styles.processingState}>
              <ActivityIndicator size="large" color="#007AFF" />
              <Text style={styles.processingTitle}>
                {userHeight && validateHeight(userHeight) 
                  ? `Analyzing with your ${userHeight}\" height...` 
                  : 'Analyzing your measurements...'
                }
              </Text>
              <Text style={styles.processingSubtext}>This will take just a moment</Text>
              <TouchableOpacity 
                style={styles.cancelButton} 
                onPress={() => {
                  setLoading(false);
                  setUploadedPhotos([]);
                }}
              >
                <Text style={styles.cancelButtonText}>Cancel</Text>
              </TouchableOpacity>
            </View>
          ) : uploadedPhotos.length > 0 ? (
            <View style={styles.photoSelected}>
              <Text style={styles.photoSelectedIcon}>✅</Text>
              <Text style={styles.photoSelectedText}>Photo captured!</Text>
              <Text style={styles.photoSelectedSubtext}>
                {userHeight && validateHeight(userHeight) 
                  ? `Processing with ${userHeight}\" height calibration`
                  : 'Processing with average height'
                }
              </Text>
            </View>
          ) : null}
        </View>
      </ScrollView>

      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        style={{ display: 'none' }}
        onChange={handleFileUpload}
      />

      <GuidelinesModal />
      <CameraModal />
    </View>
  );

  const ResultsScreen = () => (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={resetApp} style={styles.backButton}>
          <Text style={styles.backButtonText}>← New</Text>
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Your Perfect Fit</Text>
        <TouchableOpacity onPress={() => setCurrentScreen('cart')} style={styles.cartButton}>
          <Text style={styles.cartButtonText}>🛒 ({cart.length})</Text>
        </TouchableOpacity>
      </View>

      {customerData?.success && (
        <>
          {customerData.height_info && (
            <View style={styles.heightInfoCard}>
              <Text style={styles.heightInfoTitle}>👤 Height Calibration</Text>
              <Text style={styles.heightInfoText}>
                Height used: {customerData.height_info.height_used}\" 
                ({customerData.height_info.height_source === 'user_provided' ? 'Your height' : 'Average height'})
              </Text>
            </View>
          )}

          <View style={styles.sizeCard}>
            <Text style={styles.sizeCardTitle}>Your recommended size</Text>
            <Text style={styles.sizeCardSize}>{customerData.size_recommendation?.size}</Text>
            <Text style={styles.sizeCardSubtext}>
              Based on {customerData.measurements?.chest?.toFixed(1)}\" chest measurement
              {customerData.height_info?.height_source === 'user_provided' && ' (height-calibrated)'}
            </Text>
          </View>

          <View style={styles.measurementsCard}>
            <Text style={styles.measurementsTitle}>Your Measurements</Text>
            
            {Object.entries(customerData.measurements || {}).map(([key, value]) => {
              if (['confidence_score', 'height'].includes(key)) return null;
              return (
                <View key={key} style={styles.measurementRow}>
                  <Text style={styles.measurementLabel}>
                    {key.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                  </Text>
                  <Text style={styles.measurementValue}>{value}\"</Text>
                </View>
              );
            })}
            
            <View style={styles.confidenceBadge}>
              <Text style={styles.confidenceText}>
                {Math.round((customerData.measurements?.confidence_score || 0) * 100)}% Accuracy
                {customerData.height_info?.height_source === 'user_provided' && ' (Height-Calibrated)'}
              </Text>
            </View>
          </View>

          <TouchableOpacity 
            style={styles.shopButton}
            onPress={() => setCurrentScreen('products')}
          >
            <Text style={styles.shopButtonText}>🛍️ Shop for Your Size ({customerData.size_recommendation?.size})</Text>
          </TouchableOpacity>
        </>
      )}
    </ScrollView>
  );

  const ProductsScreen = () => (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => setCurrentScreen('results')} style={styles.backButton}>
          <Text style={styles.backButtonText}>← Back</Text>
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Shop Perfect Fit</Text>
        <TouchableOpacity onPress={() => setCurrentScreen('cart')} style={styles.cartButton}>
          <Text style={styles.cartButtonText}>🛒 ({cart.length})</Text>
        </TouchableOpacity>
      </View>

      <View style={styles.sizeReminder}>
        <Text style={styles.sizeReminderText}>
          👔 Your recommended size: <Text style={styles.sizeReminderSize}>{customerData?.size_recommendation?.size}</Text>
        </Text>
      </View>

      <View style={styles.categoryTabs}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          {Object.keys(PRODUCT_CATEGORIES).map(category => (
            <TouchableOpacity
              key={category}
              style={[
                styles.categoryTab,
                selectedCategory === category && styles.categoryTabActive
              ]}
              onPress={() => setSelectedCategory(category)}
            >
              <Text style={[
                styles.categoryTabText,
                selectedCategory === category && styles.categoryTabTextActive
              ]}>
                {category}
              </Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>

      <ScrollView style={styles.productsContainer}>
        {PRODUCT_CATEGORIES[selectedCategory as keyof typeof PRODUCT_CATEGORIES].map(product => (
          <View key={product.id} style={styles.productCard}>
            <View style={styles.productHeader}>
              <Text style={styles.productImage}>{product.image}</Text>
              <View style={styles.productInfo}>
                <Text style={styles.productName}>{product.name}</Text>
                <Text style={styles.productPrice}>₹{product.price}</Text>
              </View>
            </View>
            
            <Text style={styles.sizesTitle}>Select Size:</Text>
            <View style={styles.sizesContainer}>
              {product.sizes.map(size => {
                const isRecommended = size === customerData?.size_recommendation?.size;
                return (
                  <TouchableOpacity
                    key={size}
                    style={[
                      styles.sizeButton,
                      isRecommended && styles.sizeButtonRecommended
                    ]}
                    onPress={() => addToCart(product, size)}
                  >
                    <Text style={[
                      styles.sizeButtonText,
                      isRecommended && styles.sizeButtonTextRecommended
                    ]}>
                      {size}
                    </Text>
                    {isRecommended && (
                      <Text style={styles.recommendedBadge}>✨</Text>
                    )}
                  </TouchableOpacity>
                );
              })}
            </View>
          </View>
        ))}
      </ScrollView>
    </View>
  );

  const CartScreen = () => {
    const totalPrice = cart.reduce((sum, item) => sum + item.price, 0);
    
    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => setCurrentScreen('products')} style={styles.backButton}>
            <Text style={styles.backButtonText}>← Back</Text>
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Your Cart</Text>
          <View style={styles.headerPlaceholder} />
        </View>

        {cart.length === 0 ? (
          <View style={styles.emptyCart}>
            <Text style={styles.emptyCartIcon}>🛒</Text>
            <Text style={styles.emptyCartTitle}>Your cart is empty</Text>
            <Text style={styles.emptyCartText}>Add some items to get started!</Text>
            <TouchableOpacity 
              style={styles.shopButton}
              onPress={() => setCurrentScreen('products')}
            >
              <Text style={styles.shopButtonText}>🛍️ Start Shopping</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <>
            <ScrollView style={styles.cartItems}>
              {cart.map((item, index) => (
                <View key={`${item.id}-${index}`} style={styles.cartItem}>
                  <Text style={styles.cartItemImage}>{item.image}</Text>
                  <View style={styles.cartItemInfo}>
                    <Text style={styles.cartItemName}>{item.name}</Text>
                    <Text style={styles.cartItemSize}>
                      Size: {item.selectedSize}
                      {item.isRecommendedSize && <Text style={styles.recommendedLabel}> ✨ Perfect fit!</Text>}
                      {!item.isRecommendedSize && <Text style={styles.notRecommendedLabel}> (Recommended: {item.recommendedSize})</Text>}
                    </Text>
                    <Text style={styles.cartItemPrice}>₹{item.price}</Text>
                  </View>
                  <TouchableOpacity 
                    style={styles.removeButton}
                    onPress={() => removeFromCart(index)}
                  >
                    <Text style={styles.removeButtonText}>✕</Text>
                  </TouchableOpacity>
                </View>
              ))}
            </ScrollView>

            <View style={styles.cartFooter}>
              <View style={styles.totalContainer}>
                <Text style={styles.totalText}>Total: ₹{totalPrice}</Text>
              </View>
              <TouchableOpacity 
                style={styles.checkoutButton}
                onPress={() => Alert.alert('Checkout', 'Checkout functionality would be implemented here!')}
              >
                <Text style={styles.checkoutButtonText}>🛒 Checkout ({cart.length} items)</Text>
              </TouchableOpacity>
            </View>
          </>
        )}
      </View>
    );
  };

  return (
    <View style={{ flex: 1 }}>
      <StatusBar style="dark" />
      {currentScreen === 'welcome' && <WelcomeScreen />}
      {currentScreen === 'capture' && <CaptureScreen />}
      {currentScreen === 'results' && <ResultsScreen />}
      {currentScreen === 'products' && <ProductsScreen />}
      {currentScreen === 'cart' && <CartScreen />}
    </View>
  );
}

const styles = StyleSheet.create({
  // ... [Keep all existing styles] ...
  // I'll add the new styles for product selection below

  container: { flex: 1, backgroundColor: '#ffffff' },
  
  // Mobile-specific notice
  mobileNotice: {
    backgroundColor: '#e3f2fd',
    padding: 16,
    borderRadius: 12,
    marginBottom: 20
  },
  mobileNoticeTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1976d2',
    marginBottom: 8
  },
  mobileNoticeText: {
    fontSize: 14,
    color: '#1565c0',
    lineHeight: 20
  },

  // Hero Section
  heroSection: { 
    backgroundColor: '#007AFF',
    paddingVertical: 50, 
    paddingHorizontal: 24,
    alignItems: 'center'
  },
  heroContent: { maxWidth: 400, alignItems: 'center' },
  heroTitle: { 
    fontSize: 26, 
    fontWeight: 'bold', 
    color: 'white', 
    textAlign: 'center', 
    marginBottom: 14,
    lineHeight: 32
  },
  heroSubtitle: { 
    fontSize: 15, 
    color: 'rgba(255,255,255,0.9)', 
    textAlign: 'center',
    lineHeight: 20
  },
  mobileSubtitle: {
    fontSize: 13,
    color: 'rgba(255,255,255,0.8)',
    textAlign: 'center',
    marginTop: 8,
    fontStyle: 'italic'
  },

  // Height Section
  heightSection: {
    backgroundColor: '#f8f9fa',
    padding: 20,
    alignItems: 'center'
  },
  heightTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 6
  },
  heightSubtitle: {
    fontSize: 13,
    color: '#666',
    marginBottom: 16
  },
  heightInputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10
  },
  heightInput: {
    backgroundColor: 'white',
    borderWidth: 2,
    borderColor: '#007AFF',
    borderRadius: 8,
    paddingHorizontal: 14,
    paddingVertical: 10,
    fontSize: 16,
    fontWeight: 'bold',
    textAlign: 'center',
    width: 70,
    marginRight: 10
  },
  heightInputError: {
    borderColor: '#FF3B30'
  },
  heightUnit: {
    fontSize: 14,
    color: '#666',
    fontWeight: '500'
  },
  heightError: {
    fontSize: 12,
    color: '#FF3B30',
    marginBottom: 6
  },
  heightValid: {
    fontSize: 12,
    color: '#34C759',
    marginBottom: 6,
    fontWeight: '500'
  },
  heightExamples: {
    fontSize: 11,
    color: '#666',
    textAlign: 'center'
  },
  heightDisplay: {
    backgroundColor: '#e8f5e8',
    padding: 14,
    alignItems: 'center'
  },
  heightDisplayText: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#2e7d32',
    marginBottom: 3
  },
  heightDisplaySubtext: {
    fontSize: 11,
    color: '#4caf50'
  },
  heightInfoCard: {
    backgroundColor: '#e3f2fd',
    margin: 20,
    padding: 18,
    borderRadius: 12
  },
  heightInfoTitle: {
    fontSize: 15,
    fontWeight: 'bold',
    color: '#1976d2',
    marginBottom: 6
  },
  heightInfoText: {
    fontSize: 13,
    color: '#1565c0',
    marginBottom: 6
  },

  // Features Section
  featuresSection: { padding: 20 },
  featureCard: { 
    backgroundColor: 'white',
    padding: 18, 
    borderRadius: 12, 
    marginBottom: 14,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 4,
    elevation: 3
  },
  featureIcon: { 
    width: 45, 
    height: 45, 
    borderRadius: 22, 
    backgroundColor: '#007AFF', 
    alignItems: 'center', 
    justifyContent: 'center',
    marginBottom: 10
  },
  featureIconText: { fontSize: 18 },
  featureTitle: { 
    fontSize: 15, 
    fontWeight: 'bold', 
    color: '#1a1a1a', 
    marginBottom: 5,
    textAlign: 'center'
  },
  featureDescription: { 
    fontSize: 13, 
    color: '#666', 
    textAlign: 'center',
    lineHeight: 18
  },

  // CTA Section
  ctaSection: { padding: 20, alignItems: 'center' },
  primaryButton: { 
    backgroundColor: '#007AFF', 
    paddingVertical: 14, 
    paddingHorizontal: 20, 
    borderRadius: 12, 
    width: '100%',
    alignItems: 'center',
    marginBottom: 10
  },
  demoButton: {
    backgroundColor: '#34C759'
  },
  primaryButtonText: { 
    color: 'white', 
    fontSize: 15, 
    fontWeight: 'bold'
  },
  ctaSubtext: { 
    fontSize: 11, 
    color: '#666', 
    marginBottom: 10,
    textAlign: 'center'
  },

  // Header with cart
  header: { 
    flexDirection: 'row', 
    alignItems: 'center', 
    justifyContent: 'space-between',
    paddingHorizontal: 20, 
    paddingVertical: 14,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0'
  },
  backButton: { padding: 6 },
  backButtonText: { fontSize: 15, color: '#007AFF' },
  headerTitle: { fontSize: 17, fontWeight: 'bold', color: '#1a1a1a' },
  headerPlaceholder: { width: 45 },
  cartButton: { padding: 6 },
  cartButtonText: { fontSize: 15, color: '#007AFF', fontWeight: 'bold' },

  // Shop button
  shopButton: {
    backgroundColor: '#34C759',
    margin: 20,
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center'
  },
  shopButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold'
  },

  // Size reminder
  sizeReminder: {
    backgroundColor: '#e8f5e8',
    padding: 16,
    alignItems: 'center'
  },
  sizeReminderText: {
    fontSize: 14,
    color: '#2e7d32'
  },
  sizeReminderSize: {
    fontWeight: 'bold',
    fontSize: 16
  },

  // Category tabs
  categoryTabs: {
    paddingVertical: 16,
    backgroundColor: '#f8f9fa',
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef'
  },
  categoryTab: {
    paddingHorizontal: 20,
    paddingVertical: 10,
    marginHorizontal: 8,
    borderRadius: 20,
    backgroundColor: 'white'
  },
  categoryTabActive: {
    backgroundColor: '#007AFF'
  },
  categoryTabText: {
    fontSize: 14,
    color: '#666',
    fontWeight: '500'
  },
  categoryTabTextActive: {
    color: 'white',
    fontWeight: 'bold'
  },

  // Products
  productsContainer: {
    padding: 16
  },
  productCard: {
    backgroundColor: 'white',
    marginBottom: 16,
    borderRadius: 12,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3
  },
  productHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12
  },
  productImage: {
    fontSize: 40,
    marginRight: 16
  },
  productInfo: {
    flex: 1
  },
  productName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 4
  },
  productPrice: {
    fontSize: 14,
    color: '#34C759',
    fontWeight: 'bold'
  },
  sizesTitle: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 8
  },
  sizesContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8
  },
  sizeButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
    backgroundColor: '#f8f9fa',
    borderWidth: 1,
    borderColor: '#e9ecef',
    position: 'relative'
  },
  sizeButtonRecommended: {
    backgroundColor: '#e8f5e8',
    borderColor: '#34C759',
    borderWidth: 2
  },
  sizeButtonText: {
    fontSize: 14,
    color: '#666',
    fontWeight: '500'
  },
  sizeButtonTextRecommended: {
    color: '#2e7d32',
    fontWeight: 'bold'
  },
  recommendedBadge: {
    position: 'absolute',
    top: -6,
    right: -6,
    fontSize: 12
  },

  // Cart
  emptyCart: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 40
  },
  emptyCartIcon: {
    fontSize: 60,
    marginBottom: 16
  },
  emptyCartTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 8
  },
  emptyCartText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 24,
    textAlign: 'center'
  },
  cartItems: {
    flex: 1,
    padding: 16
  },
  cartItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3
  },
  cartItemImage: {
    fontSize: 30,
    marginRight: 12
  },
  cartItemInfo: {
    flex: 1
  },
  cartItemName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 4
  },
  cartItemSize: {
    fontSize: 14,
    color: '#666',
    marginBottom: 4
  },
  recommendedLabel: {
    color: '#34C759',
    fontWeight: 'bold'
  },
  notRecommendedLabel: {
    color: '#FF6B35',
    fontSize: 12
  },
  cartItemPrice: {
    fontSize: 14,
    color: '#34C759',
    fontWeight: 'bold'
  },
  removeButton: {
    padding: 8,
    backgroundColor: '#FF3B30',
    borderRadius: 6
  },
  removeButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold'
  },
  cartFooter: {
    padding: 16,
    borderTopWidth: 1,
    borderTopColor: '#f0f0f0',
    backgroundColor: 'white'
  },
  totalContainer: {
    marginBottom: 12
  },
  totalText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1a1a1a',
    textAlign: 'center'
  },
  checkoutButton: {
    backgroundColor: '#34C759',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center'
  },
  checkoutButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold'
  },

  // [Keep all existing modal and camera styles...]
  captureContent: { flex: 1 },
  instructionsCard: { 
    backgroundColor: '#f8f9fa', 
    margin: 20, 
    padding: 16, 
    borderRadius: 12
  },
  instructionsTitle: { 
    fontSize: 16, 
    fontWeight: 'bold', 
    color: '#1a1a1a', 
    marginBottom: 6
  },
  instructionsSubtitle: {
    fontSize: 13,
    color: '#666',
    lineHeight: 18
  },
  captureOptions: {
    padding: 20,
    gap: 16
  },
  captureOption: {
    backgroundColor: 'white',
    padding: 20,
    borderRadius: 16,
    alignItems: 'center',
    position: 'relative',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 3
  },
  captureOptionIcon: {
    fontSize: 40,
    marginBottom: 12
  },
  captureOptionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 8
  },
  captureOptionDesc: {
    fontSize: 14,
    color: '#666',
    textAlign: 'center',
    lineHeight: 20
  },
  captureOptionBadge: {
    position: 'absolute',
    top: 12,
    right: 12,
    backgroundColor: '#34C759',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12
  },
  captureOptionBadgeText: {
    fontSize: 11,
    color: 'white',
    fontWeight: 'bold'
  },
  uploadArea: { 
    margin: 20, 
    alignItems: 'center'
  },
  photoSelected: { 
    backgroundColor: '#e8f5e8', 
    padding: 20, 
    borderRadius: 12,
    alignItems: 'center',
    width: '100%'
  },
  photoSelectedIcon: { fontSize: 40, marginBottom: 12 },
  photoSelectedText: { 
    fontSize: 16, 
    fontWeight: 'bold', 
    color: '#2e7d32',
    marginBottom: 6
  },
  photoSelectedSubtext: { fontSize: 12, color: '#4caf50', textAlign: 'center' },
  processingState: { 
    backgroundColor: 'white', 
    padding: 20, 
    borderRadius: 12,
    alignItems: 'center',
    width: '100%',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3
  },
  processingTitle: { 
    fontSize: 16, 
    fontWeight: 'bold', 
    color: '#1a1a1a',
    marginTop: 12,
    marginBottom: 6,
    textAlign: 'center'
  },
  processingSubtext: { fontSize: 12, color: '#666', marginBottom: 16 },
  cancelButton: {
    backgroundColor: '#FF3B30',
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 6
  },
  cancelButtonText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold'
  },
  errorState: {
    backgroundColor: '#fff5f5',
    padding: 20,
    borderRadius: 12,
    alignItems: 'center',
    width: '100%',
    borderWidth: 1,
    borderColor: '#fed7d7'
  },
  errorIcon: { fontSize: 40, marginBottom: 12 },
  errorTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#e53e3e',
    marginBottom: 6
  },
  errorText: {
    fontSize: 12,
    color: '#c53030',
    textAlign: 'center',
    marginBottom: 16
  },
  retryButton: {
    backgroundColor: '#e53e3e',
    paddingVertical: 10,
    paddingHorizontal: 20,
    borderRadius: 8,
    marginBottom: 8
  },
  retryButtonText: {
    color: 'white',
    fontSize: 14,
    fontWeight: 'bold'
  },
  resetButton: {
    backgroundColor: '#666',
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 6
  },
  resetButtonText: {
    color: 'white',
    fontSize: 12
  },
  sizeCard: { 
    backgroundColor: '#007AFF', 
    margin: 20, 
    padding: 24, 
    borderRadius: 12,
    alignItems: 'center'
  },
  sizeCardTitle: { 
    fontSize: 14, 
    color: 'rgba(255,255,255,0.8)', 
    marginBottom: 8
  },
  sizeCardSize: { 
    fontSize: 40, 
    fontWeight: 'bold', 
    color: 'white',
    marginBottom: 8
  },
  sizeCardSubtext: { 
    fontSize: 12, 
    color: 'rgba(255,255,255,0.8)',
    textAlign: 'center'
  },
  measurementsCard: { 
    backgroundColor: 'white', 
    margin: 20, 
    padding: 20, 
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3
  },
  measurementsTitle: { 
    fontSize: 18, 
    fontWeight: 'bold', 
    color: '#1a1a1a',
    marginBottom: 16
  },
  measurementRow: { 
    flexDirection: 'row', 
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 10,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0'
  },
  measurementLabel: { fontSize: 14, color: '#666' },
  measurementValue: { fontSize: 16, fontWeight: 'bold', color: '#1a1a1a' },
  confidenceBadge: { 
    backgroundColor: '#e8f5e8', 
    paddingVertical: 6, 
    paddingHorizontal: 12,
    borderRadius: 16,
    alignSelf: 'center',
    marginTop: 16
  },
  confidenceText: { 
    fontSize: 12, 
    fontWeight: 'bold', 
    color: '#2e7d32'
  },

  // Camera Styles - Mobile Optimized
  cameraContainer: {
    flex: 1,
    backgroundColor: 'black'
  },
  cameraHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 16,
    backgroundColor: 'rgba(0,0,0,0.8)'
  },
  cameraCloseButton: {
    padding: 8
  },
  cameraCloseText: {
    fontSize: 16,
    color: 'white',
    fontWeight: 'bold'
  },
  cameraTitle: {
    fontSize: 18,
    color: 'white',
    fontWeight: 'bold'
  },
  cameraPlaceholder: {
    width: 60
  },
  cameraViewContainer: {
    flex: 1,
    position: 'relative'
  },
  cameraView: {
    width: '100%',
    height: '100%',
    objectFit: 'cover'
  },
  mobileCamera: {
    objectFit: 'cover'
  },
  cameraOverlay: {
    position: 'absolute',
    top: 20,
    left: 20,
    right: 20,
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 16,
    borderRadius: 12
  },
  mobileCameraOverlay: {
    top: 40,
    padding: 12
  },
  cameraInstructions: {
    color: 'white',
    fontSize: 14,
    textAlign: 'center',
    lineHeight: 20
  },
  cameraControls: {
    padding: 40,
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.8)'
  },
  mobileCameraControls: {
    padding: 30
  },
  captureButton: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: 'white',
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 4,
    borderColor: '#007AFF'
  },
  mobileCaptureButton: {
    width: 70,
    height: 70,
    borderRadius: 35
  },
  captureButtonInner: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: '#007AFF',
    alignItems: 'center',
    justifyContent: 'center'
  },
  captureButtonText: {
    fontSize: 24
  },

  // Modal Styles
  modalContainer: {
    flex: 1,
    backgroundColor: 'white'
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0'
  },
  modalTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1a1a1a'
  },
  closeButton: {
    padding: 8
  },
  closeButtonText: {
    fontSize: 18,
    color: '#666'
  },
  modalContent: {
    flex: 1,
    paddingHorizontal: 20
  },
  
  guidelineSection: {
    marginVertical: 20
  },
  guidelineTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 16
  },
  guidelineItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 16
  },
  guidelineIcon: {
    fontSize: 24,
    marginRight: 12,
    width: 30
  },
  guidelineTextContainer: {
    flex: 1
  },
  guidelineText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1a1a1a',
    marginBottom: 4
  },
  guidelineSubtext: {
    fontSize: 14,
    color: '#666',
    lineHeight: 20
  },

  accuracySection: {
    backgroundColor: '#e8f5e8',
    padding: 20,
    borderRadius: 12,
    marginVertical: 20,
    alignItems: 'center'
  },
  accuracyTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#2e7d32',
    marginBottom: 10
  },
  accuracyText: {
    fontSize: 15,
    color: '#4caf50',
    textAlign: 'center',
    lineHeight: 22
  },
  accuracyHighlight: {
    fontWeight: 'bold',
    color: '#2e7d32'
  },

  modalFooter: {
    flexDirection: 'row',
    paddingHorizontal: 20,
    paddingVertical: 20,
    paddingBottom: 40,
    gap: 12
  },
  modalButton: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: 'center'
  },
  primaryModalButton: {
    backgroundColor: '#007AFF'
  },
  secondaryButton: {
    backgroundColor: '#f0f0f0'
  },
  secondaryButtonText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#666'
  }
});
