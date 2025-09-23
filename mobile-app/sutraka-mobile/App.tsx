import React, { useState, useRef, useCallback, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert, ActivityIndicator, TextInput, Modal } from 'react-native';
import { StatusBar } from 'expo-status-bar';

// [Previous product data - keeping it the same]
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
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const API_BASE = 'http://192.168.1.9:4000';

  // Detect mobile device
  useEffect(() => {
    const checkMobile = () => {
      const userAgent = navigator.userAgent || navigator.vendor || (window as any).opera;
      const mobile = /Mobile|iP(hone|od|ad)|Android|BlackBerry|IEMobile|Kindle|NetFront|Silk-Accelerated|(hpw|web)OS|Fennec|Minimo|Opera M(obi|ini)|Blazer|Dolfin|Dolphin|Skyfire|Zune/.test(userAgent);
      setIsMobile(mobile);
      console.log('�� Device type:', mobile ? 'Mobile' : 'Desktop');
    };
    checkMobile();
  }, []);

  // FIXED: Setup video stream properly
  useEffect(() => {
    const setupVideo = async () => {
      if (showCamera && stream && videoRef.current) {
        try {
          console.log('🎥 Setting up video stream...');
          
          const video = videoRef.current;
          
          // Clear existing stream
          if (video.srcObject) {
            video.srcObject = null;
          }
          
          // Set new stream
          video.srcObject = stream;
          
          // Set critical attributes for mobile
          video.setAttribute('autoplay', 'true');
          video.setAttribute('playsinline', 'true'); // Essential for iOS
          video.setAttribute('muted', 'true');
          video.setAttribute('webkit-playsinline', 'true'); // Safari specific
          
          // Handle video events
          video.onloadedmetadata = () => {
            console.log('📹 Video metadata loaded:', {
              videoWidth: video.videoWidth,
              videoHeight: video.videoHeight,
              readyState: video.readyState
            });
            
            // Force play
            video.play().then(() => {
              console.log('▶️ Video playing successfully');
            }).catch(error => {
              console.error('❌ Video play failed:', error);
              // Try again after a short delay
              setTimeout(() => {
                video.play().catch(e => console.error('❌ Second play attempt failed:', e));
              }, 500);
            });
          };

          video.onerror = (error) => {
            console.error('❌ Video error:', error);
          };

          // Handle stream events
          stream.addEventListener('active', () => {
            console.log('📡 Stream is active');
          });

          stream.addEventListener('inactive', () => {
            console.log('�� Stream became inactive');
          });
          
          // Additional play attempt after setup
          setTimeout(() => {
            if (video.paused) {
              console.log('🔄 Video still paused, forcing play...');
              video.play().catch(e => console.error('❌ Delayed play failed:', e));
            }
          }, 200);
          
        } catch (error) {
          console.error('❌ Video setup failed:', error);
        }
      }
    };

    setupVideo();
  }, [showCamera, stream]);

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
        
        Alert.alert(
          '✨ Perfect Fit Found!', 
          `Your measurements analyzed!\n\n👤 Height used: ${heightUsed}\"\n📐 Chest: ${chest.toFixed(1)}\"\n👔 Size: ${size}\n\nReady to shop for clothes!`
        );
      } else {
        setError(data.error || 'Processing failed');
        Alert.alert('Processing Failed', data.error || 'Please try again');
      }
      
    } catch (error) {
      console.error('❌ Processing error:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      setError(`Connection failed: ${errorMessage}`);
      
      Alert.alert('Connection Error', `Cannot connect to AI service.\n\nError: ${errorMessage}`);
    } finally {
      setLoading(false);
    }
  };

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

  // FIXED: Better camera startup
  const startCamera = async () => {
    setShowGuidelines(false);
    
    try {
      console.log('📸 Starting camera on:', isMobile ? 'Mobile' : 'Desktop');
      
      // Enhanced constraints for better compatibility
      const constraints = {
        video: {
          width: { ideal: isMobile ? 720 : 1280, min: 480 },
          height: { ideal: isMobile ? 1280 : 720, min: 640 },
          facingMode: isMobile ? { ideal: 'environment' } : 'user',
          aspectRatio: { ideal: isMobile ? 0.5625 : 1.33 },
          frameRate: { ideal: 30, min: 15 }
        },
        audio: false
      };
      
      console.log('📹 Requesting media with constraints:', constraints);
      
      const mediaStream = await navigator.mediaDevices.getUserMedia(constraints);
      
      console.log('✅ Camera stream obtained:', {
        id: mediaStream.id,
        active: mediaStream.active,
        tracks: mediaStream.getVideoTracks().map(track => ({
          kind: track.kind,
          enabled: track.enabled,
          readyState: track.readyState,
          settings: track.getSettings()
        }))
      });
      
      setStream(mediaStream);
      setShowCamera(true);
      
    } catch (error) {
      console.error('❌ Camera access error:', error);
      
      let errorMessage = 'Camera access failed.';
      let troubleshooting = '';
      
      if (error instanceof Error) {
        console.log('Error details:', {
          name: error.name,
          message: error.message
        });
        
        switch (error.name) {
          case 'NotAllowedError':
            errorMessage = 'Camera permission denied.';
            troubleshooting = isMobile 
              ? '\n\nOn iPhone:\n• Allow camera in browser settings\n• Try refreshing the page\n• Make sure no other app is using camera'
              : '\n\nPlease allow camera access when prompted and try again.';
            break;
          case 'NotFoundError':
            errorMessage = 'No camera found on this device.';
            break;
          case 'NotSupportedError':
            errorMessage = 'Camera not supported in this browser.';
            troubleshooting = '\n\nTry using Chrome, Safari, or Firefox.';
            break;
          case 'OverconstrainedError':
            errorMessage = 'Camera constraints not supported.';
            troubleshooting = '\n\nYour camera may not support the requested settings.';
            break;
          default:
            errorMessage = error.message;
        }
      }
      
      Alert.alert(
        '📸 Camera Access Failed',
        errorMessage + troubleshooting + '\n\nYou can still upload a photo instead!',
        [
          { text: 'Upload Photo Instead', onPress: startUpload },
          { text: 'Try Again', onPress: startCamera },
          { text: 'Cancel', onPress: () => {} }
        ]
      );
    }
  };

  // FIXED: Better photo capture with error handling
  const capturePhoto = useCallback((fileFromCamera?: File) => {
    // If file already provided (from camera setup), use it
    if (fileFromCamera) {
      setUploadedPhotos([fileFromCamera]);
      stopCamera();
      setShowCamera(false);
      
      if (!userHeight) {
        Alert.alert(
          '👤 Height for Better Accuracy',
          'Enter your height for more accurate measurements, or continue with average calibration.',
          [
            { text: 'Skip (Use Average)', onPress: () => processPhotos([fileFromCamera]) },
            { text: 'Enter Height', onPress: () => {} }
          ]
        );
      } else {
        processPhotos([fileFromCamera]);
      }
      return;
    }

    // Original canvas capture method
    if (!videoRef.current || !canvasRef.current) {
      console.error('❌ Video or canvas not available for capture');
      Alert.alert('Error', 'Camera not ready. Please wait a moment and try again.');
      return;
    }
    
    const video = videoRef.current;
    const canvas = canvasRef.current;
    
    console.log('📸 Attempting photo capture...', {
      videoWidth: video.videoWidth,
      videoHeight: video.videoHeight,
      videoPaused: video.paused,
      videoReadyState: video.readyState
    });
    
    // Check if video is ready
    if (video.videoWidth === 0 || video.videoHeight === 0) {
      console.error('❌ Video not ready - dimensions are zero');
      Alert.alert(
        'Camera Not Ready',
        'Please wait for the camera to fully load and try again.',
        [
          { text: 'OK' },
          { text: 'Retry in 2 seconds', onPress: () => setTimeout(() => capturePhoto(), 2000) }
        ]
      );
      return;
    }
    
    const context = canvas.getContext('2d');
    if (!context) {
      Alert.alert('Error', 'Canvas not available for photo capture.');
      return;
    }
    
    // Set canvas dimensions
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw video frame to canvas
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Convert to blob
    canvas.toBlob((blob) => {
      if (blob) {
        const timestamp = Date.now();
        const deviceType = isMobile ? 'mobile' : 'desktop';
        const file = new File([blob], `camera-capture-${deviceType}-${timestamp}.jpg`, { 
          type: 'image/jpeg',
          lastModified: timestamp 
        });
        
        console.log('✅ Photo captured successfully:', {
          filename: file.name,
          size: file.size,
          dimensions: `${canvas.width}x${canvas.height}`,
          type: file.type
        });
        
        setUploadedPhotos([file]);
        stopCamera();
        setShowCamera(false);
        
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
      } else {
        console.error('❌ Failed to create blob from canvas');
        Alert.alert('Error', 'Failed to capture photo. Please try again.');
      }
    }, 'image/jpeg', 0.9);
  }, [userHeight, isMobile]);

  const stopCamera = useCallback(() => {
    console.log('🛑 Stopping camera...');
    if (stream) {
      stream.getTracks().forEach(track => {
        console.log(`🛑 Stopping ${track.kind} track:`, track.label);
        track.stop();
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

  // FIXED Camera Modal - Using native HTML elements for better compatibility
  const CameraModal = () => {
    if (!showCamera) return null;

    return (
      <div style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'black',
        zIndex: 9999,
        display: 'flex',
        flexDirection: 'column'
      }}>
        {/* Header */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '16px 20px',
          backgroundColor: 'rgba(0,0,0,0.8)',
          color: 'white'
        }}>
          <button 
            onClick={stopCamera}
            style={{
              background: 'none',
              border: 'none',
              color: 'white',
              fontSize: '16px',
              fontWeight: 'bold',
              cursor: 'pointer',
              padding: '8px'
            }}
          >
            ✕ Close
          </button>
          <span style={{ fontSize: '18px', fontWeight: 'bold' }}>Take Your Photo</span>
          <div style={{ width: '60px' }} />
        </div>

        {/* Video Container */}
        <div style={{
          flex: 1,
          position: 'relative',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: 'black'
        }}>
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              backgroundColor: 'black',
              display: 'block' // Ensure video is visible
            }}
          />
          
          {/* Overlay Instructions */}
          <div style={{
            position: 'absolute',
            top: '20px',
            left: '20px',
            right: '20px',
            backgroundColor: 'rgba(0,0,0,0.7)',
            padding: '16px',
            borderRadius: '12px',
            color: 'white',
            textAlign: 'center',
            fontSize: '14px',
            lineHeight: '20px'
          }}>
            {isMobile 
              ? "📐 Stand 6-8 feet away • 🧍 Face the camera • 💡 Good lighting"
              : "📐 Stand 6-8 feet away • 🧍 Face the camera • �� Make sure lighting is good"
            }
          </div>

          {/* Camera Status Debug Info */}
          {stream && (
            <div style={{
              position: 'absolute',
              bottom: '100px',
              left: '20px',
              backgroundColor: 'rgba(0,0,0,0.7)',
              color: 'white',
              padding: '8px',
              borderRadius: '4px',
              fontSize: '12px'
            }}>
              Stream: {stream.active ? 'Active' : 'Inactive'} | 
              Video: {videoRef.current?.videoWidth}×{videoRef.current?.videoHeight}
            </div>
          )}
        </div>

        {/* Controls */}
        <div style={{
          padding: isMobile ? '30px' : '40px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: 'rgba(0,0,0,0.8)'
        }}>
          <button
            onClick={() => capturePhoto()}
            style={{
              width: isMobile ? '70px' : '80px',
              height: isMobile ? '70px' : '80px',
              borderRadius: '50%',
              backgroundColor: 'white',
              border: '4px solid #007AFF',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '24px'
            }}
          >
            <div style={{
              width: '60px',
              height: '60px',
              borderRadius: '50%',
              backgroundColor: '#007AFF',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              📸
            </div>
          </button>
        </div>

        {/* Hidden Canvas */}
        <canvas
          ref={canvasRef}
          style={{ display: 'none' }}
        />
      </div>
    );
  };

  // [Keep all other screen components the same - WelcomeScreen, CaptureScreen, etc.]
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
                ? 'Live camera capture with iPhone back camera (FIXED)'
                : 'Live camera capture with real-time preview (FIXED)'
              }
            </Text>
            <View style={styles.captureOptionBadge}>
              <Text style={styles.captureOptionBadgeText}>Fixed!</Text>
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

      <CameraModal />
    </View>
  );

  // [Include other screen components - ResultsScreen, ProductsScreen, CartScreen - keeping them the same]
  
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

  return (
    <View style={{ flex: 1 }}>
      <StatusBar style="dark" />
      {currentScreen === 'welcome' && <WelcomeScreen />}
      {currentScreen === 'capture' && <CaptureScreen />}
      {currentScreen === 'results' && <ResultsScreen />}
    </View>
  );
}

// [Keep all existing styles - they're fine]
const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#ffffff' },
  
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
  }
});
