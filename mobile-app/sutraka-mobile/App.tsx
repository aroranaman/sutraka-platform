import React, { useState, useRef, useCallback, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert, ActivityIndicator, TextInput, Modal } from 'react-native';
import { StatusBar } from 'expo-status-bar';

export default function App() {
  const [currentScreen, setCurrentScreen] = useState('welcome');
  const [customerData, setCustomerData] = useState<any>(null);
  const [userProfile, setUserProfile] = useState<any>(null);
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
  const [authToken, setAuthToken] = useState<string | null>(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  
  // Product and customization states
  const [allProducts, setAllProducts] = useState<any[]>([]);
  const [filteredProducts, setFilteredProducts] = useState<any[]>([]);
  const [selectedProduct, setSelectedProduct] = useState<any>(null);
  const [customizationStep, setCustomizationStep] = useState(0);
  const [customizationData, setCustomizationData] = useState<any>({});
  const [fabricStory, setFabricStory] = useState<any>(null);
  const [showFabricDetails, setShowFabricDetails] = useState(false);
  const [virtualTryOn, setVirtualTryOn] = useState<any>(null);
  const [orders, setOrders] = useState<any[]>([]);
  
  // Filter states
  const [filters, setFilters] = useState({
    fabric: '',
    color: '',
    fit: '',
    pattern: '',
    price_min: '',
    price_max: ''
  });
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // API endpoints
  const API_ENDPOINTS = {
    measurement: 'http://192.168.1.9:4000',
    products: 'http://192.168.1.9:4001',
    users: 'http://192.168.1.9:4002',
    showcase: 'http://192.168.1.9:4003',
    orders: 'http://192.168.1.9:4004',
    integration: 'http://192.168.1.9:4005'
  };

  // Detect mobile device
  useEffect(() => {
    const checkMobile = () => {
      const userAgent = navigator.userAgent || navigator.vendor || (window as any).opera;
      const mobile = /Mobile|iP(hone|od|ad)|Android|BlackBerry|IEMobile|Kindle|NetFront|Silk-Accelerated|(hpw|web)OS|Fennec|Minimo|Opera M(obi|ini)|Blazer|Dolfin|Dolphin|Skyfire|Zune/.test(userAgent);
      setIsMobile(mobile);
    };
    checkMobile();
    
    // Check for saved auth token
    const savedToken = localStorage.getItem('sutraka_auth_token');
    if (savedToken) {
      setAuthToken(savedToken);
      setIsLoggedIn(true);
      loadUserProfile(savedToken);
    }
    
    // Load initial products
    loadProducts();
  }, []);

  // Load user profile
  const loadUserProfile = async (token: string) => {
    try {
      const response = await fetch(`${API_ENDPOINTS.users}/profile`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const profile = await response.json();
        setUserProfile(profile);
        
        // Set height from profile if available
        if (profile.measurements?.height) {
          setUserHeight(profile.measurements.height.toString());
        }
      }
    } catch (error) {
      console.error('Profile load failed:', error);
    }
  };

  // Load products from catalog
  const loadProducts = async () => {
    try {
      setLoading(true);
      
      // Load all categories
      const categories = ['tshirts', 'shirts', 'pants'];
      let allLoadedProducts: any[] = [];
      
      for (const category of categories) {
        const response = await fetch(
          `${API_ENDPOINTS.products}/products/category/${category}?limit=100`
        );
        
        if (response.ok) {
          const data = await response.json();
          const productsWithCategory = data.products.map((p: any) => ({
            ...p,
            category: category,
            image: getCategoryEmoji(category)
          }));
          allLoadedProducts = [...allLoadedProducts, ...productsWithCategory];
        }
      }
      
      setAllProducts(allLoadedProducts);
      setFilteredProducts(allLoadedProducts);
    } catch (error) {
      console.error('Products load failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const getCategoryEmoji = (category: string) => {
    const emojis = {
      'tshirts': '👕',
      'shirts': '👔', 
      'pants': '👖'
    };
    return emojis[category as keyof typeof emojis] || '👕';
  };

  // Authentication functions
  const handleLogin = async (email: string, password: string) => {
    try {
      const response = await fetch(`${API_ENDPOINTS.users}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });
      
      if (response.ok) {
        const data = await response.json();
        setAuthToken(data.token);
        setIsLoggedIn(true);
        localStorage.setItem('sutraka_auth_token', data.token);
        setUserProfile(data.user);
        Alert.alert('Success', 'Login successful!');
        setCurrentScreen('welcome');
      } else {
        const error = await response.json();
        Alert.alert('Login Failed', error.detail);
      }
    } catch (error) {
      Alert.alert('Error', 'Login request failed');
    }
  };

  const handleRegister = async (name: string, email: string, password: string, phone: string) => {
    try {
      const response = await fetch(`${API_ENDPOINTS.users}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password, phone })
      });
      
      if (response.ok) {
        const data = await response.json();
        setAuthToken(data.token);
        setIsLoggedIn(true);
        localStorage.setItem('sutraka_auth_token', data.token);
        setUserProfile(data.user);
        Alert.alert('Success', 'Registration successful!');
        setCurrentScreen('welcome');
      } else {
        const error = await response.json();
        Alert.alert('Registration Failed', error.detail);
      }
    } catch (error) {
      Alert.alert('Error', 'Registration request failed');
    }
  };

  // Enhanced measurement processing
  const processPhotos = async (photoFiles?: File[]) => {
    setLoading(true);
    setError('');
    
    try {
      let response;
      
      if (photoFiles && photoFiles.length > 0) {
        const file = photoFiles[0];
        const formData = new FormData();
        formData.append('file', file);
        
        if (userHeight && parseFloat(userHeight) > 0) {
          formData.append('height', userHeight);
        }
        
        response = await fetch(`${API_ENDPOINTS.measurement}/measure/upload`, {
          method: 'POST',
          body: formData
        });
      } else {
        response = await fetch(`${API_ENDPOINTS.measurement}/measure/demo`, {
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
        
        // Save measurements to user profile if logged in
        if (isLoggedIn && authToken) {
          await saveMeasurements(data.measurements);
        }
        
        setCurrentScreen('results');
        
        Alert.alert(
          '✨ Perfect Fit Found!', 
          `Your measurements analyzed!\n\n👤 Height used: ${data.height_info?.height_used}\"\n📐 Chest: ${data.measurements?.chest?.toFixed(1)}\"\n👔 Size: ${data.size_recommendation?.size}\n\nReady to explore custom clothing!`
        );
      } else {
        setError(data.error || 'Processing failed');
        Alert.alert('Processing Failed', data.error || 'Please try again');
      }
      
    } catch (error) {
      console.error('Processing error:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      setError(`Connection failed: ${errorMessage}`);
      Alert.alert('Connection Error', `Cannot connect to AI service.\n\nError: ${errorMessage}`);
    } finally {
      setLoading(false);
    }
  };

  // Save measurements to user profile
  const saveMeasurements = async (measurements: any) => {
    try {
      await fetch(`${API_ENDPOINTS.users}/measurements`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({
          ...measurements,
          height: parseFloat(userHeight) || measurements.height
        })
      });
    } catch (error) {
      console.error('Measurements save failed:', error);
    }
  };

  // Enhanced product filtering
  const applyFilters = useCallback(async () => {
    try {
      setLoading(true);
      
      const response = await fetch(`${API_ENDPOINTS.products}/products/bulk-filter`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(filters)
      });
      
      if (response.ok) {
        const data = await response.json();
        setFilteredProducts(data.products.map((p: any) => ({
          ...p,
          image: getCategoryEmoji(p.id.split('-')[0])
        })));
      }
    } catch (error) {
      console.error('Filter application failed:', error);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  // Start customization journey
  const startCustomization = async (product: any) => {
    setSelectedProduct(product);
    setCustomizationStep(0);
    setCustomizationData({
      fabric: '',
      color: '',
      fit: customerData?.size_recommendation?.size || 'M',
      collar_style: '',
      cuff_style: '',
      monogram: '',
      special_instructions: ''
    });
    setCurrentScreen('customization');
    
    // Load product showcase
    try {
      const response = await fetch(
        `${API_ENDPOINTS.showcase}/showcase/${product.id}?fabric=${product.fabric}&color=${product.color}&fit=${product.fit}`
      );
      
      if (response.ok) {
        const showcase = await response.json();
        setSelectedProduct({ ...product, showcase });
      }
    } catch (error) {
      console.error('Showcase load failed:', error);
    }
  };

  // Load fabric story
  const loadFabricStory = async (fabricKey: string) => {
    try {
      const response = await fetch(`${API_ENDPOINTS.showcase}/fabric/${fabricKey}/story`);
      
      if (response.ok) {
        const story = await response.json();
        setFabricStory(story);
        setShowFabricDetails(true);
      }
    } catch (error) {
      console.error('Fabric story load failed:', error);
    }
  };

  // Virtual try-on
  const performVirtualTryOn = async () => {
    if (!customerData?.measurements || !selectedProduct) return;
    
    try {
      const response = await fetch(`${API_ENDPOINTS.showcase}/virtual-tryOn`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          measurements: customerData.measurements,
          product: {
            id: selectedProduct.id,
            size: customizationData.fit,
            fabric: customizationData.fabric,
            color: customizationData.color
          }
        })
      });
      
      if (response.ok) {
        const tryOnData = await response.json();
        setVirtualTryOn(tryOnData);
      }
    } catch (error) {
      console.error('Virtual try-on failed:', error);
    }
  };

  // Place custom order
  const placeCustomOrder = async () => {
    if (!isLoggedIn) {
      Alert.alert('Login Required', 'Please login to place orders');
      setCurrentScreen('login');
      return;
    }
    
    if (!selectedProduct || !customizationData.fabric || !customizationData.color) {
      Alert.alert('Incomplete Selection', 'Please complete all customization options');
      return;
    }
    
    try {
      setLoading(true);
      
      // Create order through integration service
      const orderData = {
        product_id: selectedProduct.id,
        base_price: selectedProduct.price,
        customization_details: {
          fabric_key: customizationData.fabric,
          color: customizationData.color,
          fit: customizationData.fit,
          collar_style: customizationData.collar_style,
          cuff_style: customizationData.cuff_style,
          monogram: customizationData.monogram,
          special_instructions: customizationData.special_instructions
        },
        measurements: customerData?.measurements || {},
        shipping_address: userProfile?.shipping_address || {
          name: userProfile?.user?.name || '',
          phone: userProfile?.user?.phone || '',
          address: 'Address needed',
          city: 'Delhi',
          pincode: '110001'
        }
      };
      
      const response = await fetch(`${API_ENDPOINTS.integration}/create-order`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify(orderData)
      });
      
      if (response.ok) {
        const order = await response.json();
        
        Alert.alert(
          'Order Placed Successfully! ��',
          `Order ID: ${order.order_id}\nTotal: ₹${order.total_amount}\nEstimated delivery: ${new Date(order.estimated_delivery).toLocaleDateString()}\n\nYour custom piece will be crafted by expert artisans!`,
          [
            { text: 'Track Order', onPress: () => setCurrentScreen('orders') },
            { text: 'Continue Shopping', onPress: () => setCurrentScreen('products') }
          ]
        );
        
        // Clear customization data
        setSelectedProduct(null);
        setCustomizationData({});
        setCustomizationStep(0);
        
      } else {
        const error = await response.json();
        Alert.alert('Order Failed', error.detail);
      }
      
    } catch (error) {
      console.error('Order placement failed:', error);
      Alert.alert('Error', 'Failed to place order. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Load user orders
  const loadUserOrders = async () => {
    if (!isLoggedIn || !authToken) return;
    
    try {
      const response = await fetch(`${API_ENDPOINTS.users}/orders`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setOrders(data.orders);
      }
    } catch (error) {
      console.error('Orders load failed:', error);
    }
  };

  // Camera functions (keeping existing camera code)
  const handleFileUpload = (event: any) => {
    const files = Array.from(event.target.files) as File[];
    if (files.length === 0) return;
    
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
      
      const mediaStream = await navigator.mediaDevices.getUserMedia(constraints);
      setStream(mediaStream);
      setShowCamera(true);
      
    } catch (error) {
      console.error('Camera access error:', error);
      Alert.alert(
        '📸 Camera Access Failed',
        'Cannot access camera. You can still upload a photo instead!',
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
    
    if (!context || video.videoWidth === 0 || video.videoHeight === 0) {
      Alert.alert('Camera Not Ready', 'Please wait for camera to fully load');
      return;
    }
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    canvas.toBlob((blob) => {
      if (blob) {
        const file = new File([blob], `camera-capture-${Date.now()}.jpg`, { type: 'image/jpeg' });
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
      }
    }, 'image/jpeg', 0.9);
  }, [userHeight]);

  const stopCamera = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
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

  // Setup video stream
  useEffect(() => {
    if (showCamera && stream && videoRef.current) {
      const video = videoRef.current;
      video.srcObject = stream;
      video.setAttribute('autoplay', 'true');
      video.setAttribute('playsinline', 'true');
      video.setAttribute('muted', 'true');
      
      video.onloadedmetadata = () => {
        video.play().catch(console.error);
      };
    }
  }, [showCamera, stream]);

  const validateHeight = (height: string): boolean => {
    const heightNum = parseFloat(height);
    return !isNaN(heightNum) && heightNum >= 48 && heightNum <= 84;
  };

  const resetApp = () => {
    setCurrentScreen('welcome');
    setUploadedPhotos([]);
    setCustomerData(null);
    setSelectedProduct(null);
    setCustomizationData({});
    setCustomizationStep(0);
    setLoading(false);
    setError('');
    stopCamera();
  };

  // SCREEN COMPONENTS

  const LoginScreen = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [isRegistering, setIsRegistering] = useState(false);
    const [name, setName] = useState('');
    const [phone, setPhone] = useState('');

    return (
      <ScrollView style={styles.container}>
        <View style={styles.loginContainer}>
          <Text style={styles.loginTitle}>
            {isRegistering ? 'Create Account' : 'Welcome Back'}
          </Text>
          <Text style={styles.loginSubtitle}>
            {isRegistering ? 'Join Sutraka for custom-fit clothing' : 'Sign in to continue your journey'}
          </Text>

          {isRegistering && (
            <>
              <TextInput
                style={styles.loginInput}
                placeholder="Full Name"
                value={name}
                onChangeText={setName}
              />
              <TextInput
                style={styles.loginInput}
                placeholder="Phone Number"
                value={phone}
                onChangeText={setPhone}
                keyboardType="phone-pad"
              />
            </>
          )}

          <TextInput
            style={styles.loginInput}
            placeholder="Email"
            value={email}
            onChangeText={setEmail}
            keyboardType="email-address"
            autoCapitalize="none"
          />

          <TextInput
            style={styles.loginInput}
            placeholder="Password"
            value={password}
            onChangeText={setPassword}
            secureTextEntry
          />

          <TouchableOpacity
            style={styles.loginButton}
            onPress={() => {
              if (isRegistering) {
                if (name && email && password) {
                  handleRegister(name, email, password, phone);
                } else {
                  Alert.alert('Error', 'Please fill all required fields');
                }
              } else {
                if (email && password) {
                  handleLogin(email, password);
                } else {
                  Alert.alert('Error', 'Please enter email and password');
                }
              }
            }}
          >
            <Text style={styles.loginButtonText}>
              {isRegistering ? 'Create Account' : 'Sign In'}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            onPress={() => setIsRegistering(!isRegistering)}
            style={styles.switchAuthMode}
          >
            <Text style={styles.switchAuthText}>
              {isRegistering 
                ? 'Already have an account? Sign In' 
                : 'Need an account? Create One'
              }
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            onPress={() => setCurrentScreen('welcome')}
            style={styles.guestButton}
          >
            <Text style={styles.guestButtonText}>Continue as Guest</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    );
  };

  const WelcomeScreen = () => (
    <ScrollView style={styles.container}>
      <View style={styles.heroSection}>
        <View style={styles.heroContent}>
          <Text style={styles.heroTitle}>Find clothes that fit you perfectly</Text>
          <Text style={styles.heroSubtitle}>
            AI-powered measurements with 200+ custom clothing options
          </Text>
          {isMobile && (
            <Text style={styles.mobileSubtitle}>
              📱 Optimized for iPhone camera capture
            </Text>
          )}
        </View>
      </View>

      <View style={styles.userSection}>
        {isLoggedIn ? (
          <View style={styles.userWelcome}>
            <Text style={styles.userWelcomeText}>
              Welcome back, {userProfile?.user?.name}! 👋
            </Text>
            <TouchableOpacity
              onPress={() => {
                setIsLoggedIn(false);
                setAuthToken(null);
                setUserProfile(null);
                localStorage.removeItem('sutraka_auth_token');
              }}
              style={styles.logoutButton}
            >
              <Text style={styles.logoutButtonText}>Logout</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <TouchableOpacity
            onPress={() => setCurrentScreen('login')}
            style={styles.loginPrompt}
          >
            <Text style={styles.loginPromptText}>👤 Sign In for Saved Measurements</Text>
          </TouchableOpacity>
        )}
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
            <Text style={styles.featureIconText}>🎨</Text>
          </View>
          <Text style={styles.featureTitle}>200+ Custom Options</Text>
          <Text style={styles.featureDescription}>
            Premium fabrics, colors, patterns, and fits from Indian artisans
          </Text>
        </View>

        <View style={styles.featureCard}>
          <View style={styles.featureIcon}>
            <Text style={styles.featureIconText}>📸</Text>
          </View>
          <Text style={styles.featureTitle}>
            {isMobile ? 'iPhone Camera Capture' : 'Live Camera Capture'}
          </Text>
          <Text style={styles.featureDescription}>
            AI-powered measurements with height calibration
          </Text>
        </View>

        <View style={styles.featureCard}>
          <View style={styles.featureIcon}>
            <Text style={styles.featureIconText}>👔</Text>
          </View>
          <Text style={styles.featureTitle}>Perfect Custom Fit</Text>
          <Text style={styles.featureDescription}>
            Crafted by master artisans for your exact measurements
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
        
        {customerData?.measurements && (
          <TouchableOpacity 
            style={[styles.primaryButton, styles.exploreButton]} 
            onPress={() => setCurrentScreen('products')}
          >
            <Text style={styles.primaryButtonText}>
              Explore 200+ Custom Clothes
            </Text>
          </TouchableOpacity>
        )}
        
        <TouchableOpacity 
          style={[styles.primaryButton, styles.demoButton]} 
          onPress={() => processPhotos()}
        >
          <Text style={styles.primaryButtonText}>Try Demo First</Text>
        </TouchableOpacity>
      </View>

      {CameraModal()}
      {GuidelinesModal()}
    </ScrollView>
  );

  // Enhanced Products Screen
  const ProductsScreen = () => {
    const [searchQuery, setSearchQuery] = useState('');

    useEffect(() => {
      if (currentScreen === 'products' && allProducts.length === 0) {
        loadProducts();
      }
    }, [currentScreen]);

    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => setCurrentScreen('welcome')} style={styles.backButton}>
            <Text style={styles.backButtonText}>← Back</Text>
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Custom Clothing</Text>
          <TouchableOpacity onPress={() => setCurrentScreen('cart')} style={styles.cartButton}>
            <Text style={styles.cartButtonText}>🛒 ({cart.length})</Text>
          </TouchableOpacity>
        </View>

        {customerData?.size_recommendation && (
          <View style={styles.sizeReminder}>
            <Text style={styles.sizeReminderText}>
              👔 Your recommended size: <Text style={styles.sizeReminderSize}>{customerData.size_recommendation.size}</Text>
            </Text>
            <Text style={styles.sizeReminderSubtext}>
              Height-calibrated: {customerData.height_info?.height_used}\"
            </Text>
          </View>
        )}

        {/* Search and Filters */}
        <View style={styles.searchSection}>
          <TextInput
            style={styles.searchInput}
            placeholder="Search fabrics, colors, styles..."
            value={searchQuery}
            onChangeText={setSearchQuery}
          />
          
          <TouchableOpacity style={styles.filterButton} onPress={() => Alert.alert('Filters', 'Advanced filters coming soon!')}>
            <Text style={styles.filterButtonText}>🔍 Filter</Text>
          </TouchableOpacity>
        </View>

        {/* Product Stats */}
        <View style={styles.productStats}>
          <Text style={styles.productStatsText}>
            {filteredProducts.length} products • Premium fabrics • Custom fit
          </Text>
        </View>

        <ScrollView style={styles.productsContainer}>
          {loading ? (
            <View style={styles.loadingContainer}>
              <ActivityIndicator size="large" color="#007AFF" />
              <Text style={styles.loadingText}>Loading premium clothing...</Text>
            </View>
          ) : (
            filteredProducts.map((product: any) => (
              <View key={product.id} style={styles.productCard}>
                <View style={styles.productHeader}>
                  <Text style={styles.productImage}>{product.image}</Text>
                  <View style={styles.productInfo}>
                    <Text style={styles.productName}>{product.name}</Text>
                    <Text style={styles.productPrice}>₹{product.price}</Text>
                    <Text style={styles.productFabric}>
                      {product.fabric} • {product.color} • {product.fit}
                    </Text>
                    {product.availability && (
                      <Text style={styles.productAvailable}>✅ Available for customization</Text>
                    )}
                  </View>
                </View>
                
                <Text style={styles.productDescription}>{product.description}</Text>
                
                <View style={styles.productActions}>
                  <TouchableOpacity
                    style={styles.customizeButton}
                    onPress={() => startCustomization(product)}
                  >
                    <Text style={styles.customizeButtonText}>🎨 Customize & Order</Text>
                  </TouchableOpacity>
                  
                  <TouchableOpacity
                    style={styles.quickAddButton}
                    onPress={() => {
                      const cartItem = {
                        ...product,
                        selectedSize: customerData?.size_recommendation?.size || 'M',
                        isRecommendedSize: true,
                        timestamp: Date.now()
                      };
                      setCart(prev => [...prev, cartItem]);
                      Alert.alert('Added to Cart!', `${product.name} added with recommended size`);
                    }}
                  >
                    <Text style={styles.quickAddButtonText}>Quick Add</Text>
                  </TouchableOpacity>
                </View>
                
                <TouchableOpacity
                  onPress={() => loadFabricStory(product.fabric.toLowerCase().replace(' ', '_'))}
                  style={styles.fabricStoryButton}
                >
                  <Text style={styles.fabricStoryButtonText}>📖 Read Fabric Story</Text>
                </TouchableOpacity>
              </View>
            ))
          )}
        </ScrollView>

        {FabricDetailsModal()}
      </View>
    );
  };

  // Customization Journey Screen
  const CustomizationScreen = () => {
    const customizationSteps = [
      'Choose Fabric',
      'Select Color', 
      'Pick Fit',
      'Add Details',
      'Review & Order'
    ];

    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => setCurrentScreen('products')} style={styles.backButton}>
            <Text style={styles.backButtonText}>← Back</Text>
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Customize Your {selectedProduct?.name}</Text>
          <View style={styles.headerPlaceholder} />
        </View>

        {/* Progress Indicator */}
        <View style={styles.progressContainer}>
          <Text style={styles.progressText}>
            Step {customizationStep + 1} of {customizationSteps.length}: {customizationSteps[customizationStep]}
          </Text>
          <View style={styles.progressBar}>
            <View 
              style={[
                styles.progressFill, 
                { width: `${((customizationStep + 1) / customizationSteps.length) * 100}%` }
              ]} 
            />
          </View>
        </View>

        <ScrollView style={styles.customizationContent}>
          {customizationStep === 0 && FabricSelectionStep()}
          {customizationStep === 1 && ColorSelectionStep()}
          {customizationStep === 2 && FitSelectionStep()}
          {customizationStep === 3 && DetailsSelectionStep()}
          {customizationStep === 4 && ReviewStep()}
        </ScrollView>

        {/* Navigation */}
        <View style={styles.customizationNavigation}>
          {customizationStep > 0 && (
            <TouchableOpacity
              onPress={() => setCustomizationStep(customizationStep - 1)}
              style={styles.navButton}
            >
              <Text style={styles.navButtonText}>Previous</Text>
            </TouchableOpacity>
          )}
          
          {customizationStep < customizationSteps.length - 1 ? (
            <TouchableOpacity
              onPress={() => {
                // Validate current step
                if (customizationStep === 0 && !customizationData.fabric) {
                  Alert.alert('Please select a fabric');
                  return;
                }
                if (customizationStep === 1 && !customizationData.color) {
                  Alert.alert('Please select a color');
                  return;
                }
                setCustomizationStep(customizationStep + 1);
                
                // Load virtual try-on at fit step
                if (customizationStep === 1) {
                  performVirtualTryOn();
                }
              }}
              style={[styles.navButton, styles.nextButton]}
            >
              <Text style={styles.navButtonText}>Next</Text>
            </TouchableOpacity>
          ) : (
            <TouchableOpacity
              onPress={placeCustomOrder}
              style={[styles.navButton, styles.orderButton]}
              disabled={loading}
            >
              <Text style={styles.navButtonText}>
                {loading ? 'Placing Order...' : 'Place Order'}
              </Text>
            </TouchableOpacity>
          )}
        </View>
      </View>
    );
  };

  // Customization Steps
  const FabricSelectionStep = () => {
    const fabrics = [
      { key: 'premium_cotton', name: 'Premium Cotton', price: 0, description: 'Soft, breathable, everyday comfort' },
      { key: 'linen_blend', name: 'Linen Blend', price: 200, description: 'Relaxed, textured, perfect for summer' },
      { key: 'silk_cotton', name: 'Silk Cotton', price: 500, description: 'Elegant sheen, formal occasions' },
      { key: 'khadi_cotton', name: 'Khadi Cotton', price: 150, description: 'Hand-spun, authentic Indian heritage' },
      { key: 'oxford_cotton', name: 'Oxford Cotton', price: 100, description: 'Structured, professional look' }
    ];

    return (
      <View style={styles.stepContainer}>
        <Text style={styles.stepTitle}>Choose Your Fabric</Text>
        <Text style={styles.stepSubtitle}>Each fabric tells a unique story of Indian craftsmanship</Text>
        
        {fabrics.map((fabric) => (
          <TouchableOpacity
            key={fabric.key}
            style={[
              styles.fabricOption,
              customizationData.fabric === fabric.key && styles.selectedOption
            ]}
            onPress={() => {
              setCustomizationData(prev => ({ ...prev, fabric: fabric.key }));
              loadFabricStory(fabric.key);
            }}
          >
            <View style={styles.fabricHeader}>
              <Text style={styles.fabricName}>{fabric.name}</Text>
              {fabric.price > 0 && (
                <Text style={styles.fabricPrice}>+₹{fabric.price}</Text>
              )}
            </View>
            <Text style={styles.fabricDescription}>{fabric.description}</Text>
            
            {customizationData.fabric === fabric.key && (
              <View style={styles.selectedIndicator}>
                <Text style={styles.selectedText}>✅ Selected</Text>
              </View>
            )}
          </TouchableOpacity>
        ))}
      </View>
    );
  };

  const ColorSelectionStep = () => {
    const colors = [
      { name: 'Pure White', hex: '#FFFFFF', availability: 'high' },
      { name: 'Sky Blue', hex: '#87CEEB', availability: 'high' },
      { name: 'Navy Blue', hex: '#000080', availability: 'high' },
      { name: 'Charcoal Gray', hex: '#36454F', availability: 'medium' },
      { name: 'Forest Green', hex: '#228B22', availability: 'medium' },
      { name: 'Maroon', hex: '#800000', availability: 'low' }
    ];

    return (
      <View style={styles.stepContainer}>
        <Text style={styles.stepTitle}>Select Your Color</Text>
        <Text style={styles.stepSubtitle}>Colors that complement your style</Text>
        
        <View style={styles.colorGrid}>
          {colors.map((color) => (
            <TouchableOpacity
              key={color.name}
              style={[
                styles.colorOption,
                { backgroundColor: color.hex },
                customizationData.color === color.name && styles.selectedColorOption
              ]}
              onPress={() => setCustomizationData(prev => ({ ...prev, color: color.name }))}
            >
              <View style={styles.colorOverlay}>
                <Text style={[
                  styles.colorName,
                  { color: color.hex === '#FFFFFF' ? '#000' : '#FFF' }
                ]}>
                  {color.name}
                </Text>
                <Text style={[
                  styles.colorAvailability,
                  { color: color.hex === '#FFFFFF' ? '#000' : '#FFF' }
                ]}>
                  {color.availability} availability
                </Text>
              </View>
            </TouchableOpacity>
          ))}
        </View>
      </View>
    );
  };

  const FitSelectionStep = () => {
    const fits = [
      { name: 'Slim Fit', description: 'Modern, close to body', recommended: customerData?.size_recommendation?.size === 'S' || customerData?.size_recommendation?.size === 'M' },
      { name: 'Regular Fit', description: 'Classic, comfortable', recommended: true },
      { name: 'Relaxed Fit', description: 'Loose, casual', recommended: customerData?.size_recommendation?.size === 'L' || customerData?.size_recommendation?.size === 'XL' }
    ];

    return (
      <View style={styles.stepContainer}>
        <Text style={styles.stepTitle}>Choose Your Fit</Text>
        <Text style={styles.stepSubtitle}>Based on your measurements: {customerData?.size_recommendation?.size}</Text>
        
        {virtualTryOn && (
          <View style={styles.virtualTryOnContainer}>
            <Text style={styles.virtualTryOnTitle}>Virtual Try-On Preview</Text>
            <Text style={styles.fitScore}>Fit Score: {virtualTryOn.fit_analysis?.fit_score}/100</Text>
            {virtualTryOn.fit_analysis?.recommendations?.map((rec: string, index: number) => (
              <Text key={index} style={styles.fitRecommendation}>• {rec}</Text>
            ))}
          </View>
        )}
        
        {fits.map((fit) => (
          <TouchableOpacity
            key={fit.name}
            style={[
              styles.fitOption,
              customizationData.fit === fit.name && styles.selectedOption,
              fit.recommended && styles.recommendedOption
            ]}
            onPress={() => setCustomizationData(prev => ({ ...prev, fit: fit.name }))}
          >
            <View style={styles.fitHeader}>
              <Text style={styles.fitName}>{fit.name}</Text>
              {fit.recommended && (
                <Text style={styles.recommendedBadge}>✨ Recommended</Text>
              )}
            </View>
            <Text style={styles.fitDescription}>{fit.description}</Text>
          </TouchableOpacity>
        ))}
      </View>
    );
  };

  const DetailsSelectionStep = () => (
    <View style={styles.stepContainer}>
      <Text style={styles.stepTitle}>Add Personal Touches</Text>
      <Text style={styles.stepSubtitle}>Make it uniquely yours</Text>
      
      {/* Collar Style */}
      {selectedProduct?.id?.includes('shirt') && (
        <View style={styles.detailSection}>
          <Text style={styles.detailTitle}>Collar Style (+₹99)</Text>
          <View style={styles.detailOptions}>
            {['Spread', 'Point', 'Button Down'].map((style) => (
              <TouchableOpacity
                key={style}
                style={[
                  styles.detailButton,
                  customizationData.collar_style === style && styles.selectedDetail
                ]}
                onPress={() => setCustomizationData(prev => ({ ...prev, collar_style: style }))}
              >
                <Text style={styles.detailButtonText}>{style}</Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>
      )}
      
      {/* Monogram */}
      <View style={styles.detailSection}>
        <Text style={styles.detailTitle}>Monogram (+₹199)</Text>
        <TextInput
          style={styles.monogramInput}
          placeholder="Enter initials (e.g., NK)"
          value={customizationData.monogram || ''}
          onChangeText={(text) => setCustomizationData(prev => ({ ...prev, monogram: text.toUpperCase().slice(0, 3) }))}
          maxLength={3}
        />
      </View>
      
      {/* Special Instructions */}
      <View style={styles.detailSection}>
        <Text style={styles.detailTitle}>Special Instructions</Text>
        <TextInput
          style={styles.instructionsInput}
          placeholder="Any special requests for your artisan..."
          value={customizationData.special_instructions || ''}
          onChangeText={(text) => setCustomizationData(prev => ({ ...prev, special_instructions: text }))}
          multiline
          numberOfLines={4}
        />
      </View>
    </View>
  );

  const ReviewStep = () => {
    const calculateTotal = () => {
      let total = selectedProduct?.price || 0;
      
      // Fabric premium
      const fabricPremiums: any = {
        'linen_blend': 200,
        'silk_cotton': 500,
        'khadi_cotton': 150,
        'oxford_cotton': 100
      };
      total += fabricPremiums[customizationData.fabric] || 0;
      
      // Customizations
      if (customizationData.collar_style) total += 99;
      if (customizationData.monogram) total += 199;
      
      return total;
    };

    return (
      <View style={styles.stepContainer}>
        <Text style={styles.stepTitle}>Review Your Custom Piece</Text>
        <Text style={styles.stepSubtitle}>Crafted just for you by expert artisans</Text>
        
        <View style={styles.reviewCard}>
          <Text style={styles.reviewProductName}>{selectedProduct?.name}</Text>
          
          <View style={styles.reviewSection}>
            <Text style={styles.reviewSectionTitle}>Your Selections</Text>
            <Text style={styles.reviewItem}>📏 Size: {customizationData.fit} (Recommended: {customerData?.size_recommendation?.size})</Text>
            <Text style={styles.reviewItem}>🧵 Fabric: {customizationData.fabric?.replace('_', ' ')}</Text>
            <Text style={styles.reviewItem}>🎨 Color: {customizationData.color}</Text>
            {customizationData.collar_style && (
              <Text style={styles.reviewItem}>👔 Collar: {customizationData.collar_style}</Text>
            )}
            {customizationData.monogram && (
              <Text style={styles.reviewItem}>✨ Monogram: {customizationData.monogram}</Text>
            )}
          </View>
          
          <View style={styles.reviewSection}>
            <Text style={styles.reviewSectionTitle}>Your Measurements</Text>
            {customerData?.measurements && Object.entries(customerData.measurements).map(([key, value]) => {
              if (['confidence_score', 'height'].includes(key)) return null;
              return (
                <Text key={key} style={styles.reviewItem}>
                  {key.replace('_', ' ').replace(/\b\w/g, (l: string) => l.toUpperCase())}: {value}\"
                </Text>
              );
            })}
          </View>
          
          <View style={styles.reviewSection}>
            <Text style={styles.reviewSectionTitle}>Artisan Information</Text>
            <Text style={styles.reviewItem}>👨‍🎨 Master Craftsman: Ramesh Kumar</Text>
            <Text style={styles.reviewItem}>📍 Location: Coimbatore, Tamil Nadu</Text>
            <Text style={styles.reviewItem}>⭐ Rating: 4.8/5 (15+ years experience)</Text>
            <Text style={styles.reviewItem}>⏱️ Estimated crafting time: 7-10 days</Text>
          </View>
          
          <View style={styles.priceBreakdown}>
            <Text style={styles.priceTitle}>Price Breakdown</Text>
            <View style={styles.priceRow}>
              <Text style={styles.priceLabel}>Base Price:</Text>
              <Text style={styles.priceValue}>₹{selectedProduct?.price}</Text>
            </View>
            {customizationData.fabric !== 'premium_cotton' && (
              <View style={styles.priceRow}>
                <Text style={styles.priceLabel}>Fabric Premium:</Text>
                <Text style={styles.priceValue}>₹{['linen_blend', 'silk_cotton', 'khadi_cotton', 'oxford_cotton'].includes(customizationData.fabric) ? 
                  ({'linen_blend': 200, 'silk_cotton': 500, 'khadi_cotton': 150, 'oxford_cotton': 100} as any)[customizationData.fabric] : 0}</Text>
              </View>
            )}
            {customizationData.collar_style && (
              <View style={styles.priceRow}>
                <Text style={styles.priceLabel}>Collar Customization:</Text>
                <Text style={styles.priceValue}>₹99</Text>
              </View>
            )}
            {customizationData.monogram && (
              <View style={styles.priceRow}>
                <Text style={styles.priceLabel}>Monogramming:</Text>
                <Text style={styles.priceValue}>₹199</Text>
              </View>
            )}
            <View style={[styles.priceRow, styles.totalRow]}>
              <Text style={styles.totalLabel}>Total:</Text>
              <Text style={styles.totalValue}>₹{calculateTotal()}</Text>
            </View>
          </View>
        </View>
      </View>
    );
  };

  // Orders Screen
  const OrdersScreen = () => {
    useEffect(() => {
      if (currentScreen === 'orders') {
        loadUserOrders();
      }
    }, [currentScreen]);

    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => setCurrentScreen('welcome')} style={styles.backButton}>
            <Text style={styles.backButtonText}>← Back</Text>
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Your Orders</Text>
          <View style={styles.headerPlaceholder} />
        </View>

        {!isLoggedIn ? (
          <View style={styles.loginRequired}>
            <Text style={styles.loginRequiredTitle}>Login Required</Text>
            <Text style={styles.loginRequiredText}>Sign in to view your orders</Text>
            <TouchableOpacity
              onPress={() => setCurrentScreen('login')}
              style={styles.loginRequiredButton}
            >
              <Text style={styles.loginRequiredButtonText}>Sign In</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <ScrollView style={styles.ordersContainer}>
            {orders.length === 0 ? (
              <View style={styles.emptyOrders}>
                <Text style={styles.emptyOrdersIcon}>📦</Text>
                <Text style={styles.emptyOrdersTitle}>No orders yet</Text>
                <Text style={styles.emptyOrdersText}>Start shopping for your perfect fit!</Text>
                <TouchableOpacity
                  onPress={() => setCurrentScreen('products')}
                  style={styles.shopButton}
                >
                  <Text style={styles.shopButtonText}>Explore Products</Text>
                </TouchableOpacity>
              </View>
            ) : (
              orders.map((order: any) => (
                <View key={order.id} style={styles.orderCard}>
                  <View style={styles.orderHeader}>
                    <Text style={styles.orderId}>Order #{order.id}</Text>
                    <Text style={styles.orderStatus}>{order.status}</Text>
                  </View>
                  
                  <Text style={styles.orderProduct}>{order.product_id}</Text>
                  <Text style={styles.orderAmount}>₹{order.total_amount}</Text>
                  <Text style={styles.orderDate}>
                    Placed: {new Date(order.created_at).toLocaleDateString()}
                  </Text>
                  
                  <TouchableOpacity style={styles.trackButton}>
                    <Text style={styles.trackButtonText}>Track Order</Text>
                  </TouchableOpacity>
                </View>
              ))
            )}
          </ScrollView>
        )}
      </View>
    );
  };

  // Modal Components
  const FabricDetailsModal = () => (
    <Modal
      visible={showFabricDetails}
      animationType="slide"
      presentationStyle="pageSheet"
      onRequestClose={() => setShowFabricDetails(false)}
    >
      {fabricStory && (
        <View style={styles.modalContainer}>
          <View style={styles.modalHeader}>
            <Text style={styles.modalTitle}>{fabricStory.story?.title}</Text>
            <TouchableOpacity onPress={() => setShowFabricDetails(false)}>
              <Text style={styles.closeButtonText}>✕</Text>
            </TouchableOpacity>
          </View>
          
          <ScrollView style={styles.modalContent}>
            <Text style={styles.fabricStoryText}>{fabricStory.story?.story}</Text>
            
            <View style={styles.fabricProperties}>
              <Text style={styles.fabricPropertiesTitle}>Fabric Properties</Text>
              {fabricStory.properties && Object.entries(fabricStory.properties).map(([key, value]) => (
                <View key={key} style={styles.propertyRow}>
                  <Text style={styles.propertyLabel}>{key.replace('_', ' ').toUpperCase()}:</Text>
                  <Text style={styles.propertyValue}>{value}</Text>
                </View>
              ))}
            </View>
            
            {fabricStory.story?.artisan_spotlight && (
              <View style={styles.artisanSpotlight}>
                <Text style={styles.artisanTitle}>👨‍🎨 Artisan Spotlight</Text>
                <Text style={styles.artisanText}>{fabricStory.story.artisan_spotlight}</Text>
              </View>
            )}
          </ScrollView>
        </View>
      )}
    </Modal>
  );

  const GuidelinesModal = () => (
    <Modal
      visible={showGuidelines}
      animationType="slide"
      presentationStyle="pageSheet"
      onRequestClose={() => setShowGuidelines(false)}
    >
      <View style={styles.modalContainer}>
        <View style={styles.modalHeader}>
          <Text style={styles.modalTitle}>
            📸 {captureMethod === 'camera' ? 'Camera' : 'Photo Upload'} Guidelines
          </Text>
          <TouchableOpacity onPress={() => setShowGuidelines(false)}>
            <Text style={styles.closeButtonText}>✕</Text>
          </TouchableOpacity>
        </View>

        <ScrollView style={styles.modalContent}>
          {/* Guidelines content - keeping existing */}
          <View style={styles.guidelineSection}>
            <Text style={styles.guidelineTitle}>📏 Photo Setup</Text>
            <Text style={styles.guidelineText}>• Stand 6-8 feet from camera</Text>
            <Text style={styles.guidelineText}>• Good, even lighting</Text>
            <Text style={styles.guidelineText}>• Hold phone vertically</Text>
          </View>
          
          <View style={styles.guidelineSection}>
            <Text style={styles.guidelineTitle}>🧍 Your Pose</Text>
            <Text style={styles.guidelineText}>• Face camera directly</Text>
            <Text style={styles.guidelineText}>• Arms slightly away from body</Text>
            <Text style={styles.guidelineText}>• Stand naturally, feet apart</Text>
          </View>
        </ScrollView>

        <View style={styles.modalFooter}>
          <TouchableOpacity onPress={() => setShowGuidelines(false)} style={styles.secondaryButton}>
            <Text style={styles.secondaryButtonText}>Cancel</Text>
          </TouchableOpacity>
          
          <TouchableOpacity 
            onPress={captureMethod === 'camera' ? startCamera : startUpload}
            style={styles.primaryModalButton}
          >
            <Text style={styles.primaryButtonText}>
              {captureMethod === 'camera' ? '📸 Open Camera' : '📁 Choose Photo'}
            </Text>
          </TouchableOpacity>
        </View>
      </View>
    </Modal>
  );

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
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '16px 20px',
          backgroundColor: 'rgba(0,0,0,0.8)',
          color: 'white'
        }}>
          <button onClick={stopCamera} style={{
            background: 'none',
            border: 'none',
            color: 'white',
            fontSize: '16px',
            cursor: 'pointer'
          }}>
            ✕ Close
          </button>
          <span style={{ fontSize: '18px', fontWeight: 'bold' }}>Take Your Photo</span>
          <div style={{ width: '60px' }} />
        </div>

        <div style={{ flex: 1, position: 'relative' }}>
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover'
            }}
          />
          
          <div style={{
            position: 'absolute',
            top: '20px',
            left: '20px',
            right: '20px',
            backgroundColor: 'rgba(0,0,0,0.7)',
            padding: '16px',
            borderRadius: '12px',
            color: 'white',
            textAlign: 'center'
          }}>
            Stand 6-8 feet away • Face camera • Good lighting
          </div>
        </div>

        <div style={{
          padding: '40px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: 'rgba(0,0,0,0.8)'
        }}>
          <button
            onClick={capturePhoto}
            style={{
              width: '80px',
              height: '80px',
              borderRadius: '50%',
              backgroundColor: 'white',
              border: '4px solid #007AFF',
              cursor: 'pointer',
              fontSize: '24px'
            }}
          >
            📸
          </button>
        </div>

        <canvas ref={canvasRef} style={{ display: 'none' }} />
      </div>
    );
  };

  // Keep existing screen components (CaptureScreen, ResultsScreen, CartScreen)
  const CaptureScreen = () => (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => setCurrentScreen('welcome')} style={styles.backButton}>
          <Text style={styles.backButtonText}>← Back</Text>
        </TouchableOpacity>
        <Text style={styles.headerTitle}>AI Measurement</Text>
        <View style={styles.headerPlaceholder} />
      </View>

      <ScrollView style={styles.captureContent}>
        <View style={styles.instructionsCard}>
          <Text style={styles.instructionsTitle}>Get Your Perfect Measurements</Text>
          <Text style={styles.instructionsSubtitle}>
            Our AI will analyze your photo and provide precise measurements for custom clothing
          </Text>
        </View>

        <View style={styles.captureOptions}>
          <TouchableOpacity style={styles.captureOption} onPress={showCameraGuidelines} disabled={loading}>
            <Text style={styles.captureOptionIcon}>📸</Text>
            <Text style={styles.captureOptionTitle}>Use Camera</Text>
            <Text style={styles.captureOptionDesc}>Take photo with your device camera</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.captureOption} onPress={showUploadGuidelines} disabled={loading}>
            <Text style={styles.captureOptionIcon}>📁</Text>
            <Text style={styles.captureOptionTitle}>Upload Photo</Text>
            <Text style={styles.captureOptionDesc}>Choose existing photo from device</Text>
          </TouchableOpacity>
        </View>

        {loading && (
          <View style={styles.processingState}>
            <ActivityIndicator size="large" color="#007AFF" />
            <Text style={styles.processingTitle}>Analyzing your measurements...</Text>
          </View>
        )}

        {error && (
          <View style={styles.errorState}>
            <Text style={styles.errorTitle}>Analysis Failed</Text>
            <Text style={styles.errorText}>{error}</Text>
            <TouchableOpacity onPress={resetApp} style={styles.retryButton}>
              <Text style={styles.retryButtonText}>Try Again</Text>
            </TouchableOpacity>
          </View>
        )}
      </ScrollView>

      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        style={{ display: 'none' }}
        onChange={handleFileUpload}
      />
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
            <Text style={styles.shopButtonText}>
              🛍️ Explore 200+ Custom Clothes for Size {customerData.size_recommendation?.size}
            </Text>
          </TouchableOpacity>
        </>
      )}
    </ScrollView>
  );

  // Main render
  return (
    <View style={{ flex: 1 }}>
      <StatusBar style="dark" />
      {currentScreen === 'login' && <LoginScreen />}
      {currentScreen === 'welcome' && <WelcomeScreen />}
      {currentScreen === 'capture' && <CaptureScreen />}
      {currentScreen === 'results' && <ResultsScreen />}
      {currentScreen === 'products' && <ProductsScreen />}
      {currentScreen === 'customization' && <CustomizationScreen />}
      {currentScreen === 'orders' && <OrdersScreen />}
    </View>
  );
}

// Enhanced styles with new components
const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#ffffff' },
  
  // Login styles
  loginContainer: { padding: 30, flex: 1, justifyContent: 'center' },
  loginTitle: { fontSize: 28, fontWeight: 'bold', textAlign: 'center', marginBottom: 10 },
  loginSubtitle: { fontSize: 16, color: '#666', textAlign: 'center', marginBottom: 30 },
  loginInput: { 
    borderWidth: 1, 
    borderColor: '#ddd', 
    borderRadius: 8, 
    padding: 15, 
    marginBottom: 15, 
    fontSize: 16 
  },
  loginButton: { 
    backgroundColor: '#007AFF', 
    padding: 15, 
    borderRadius: 8, 
    marginBottom: 15 
  },
  loginButtonText: { color: 'white', textAlign: 'center', fontSize: 16, fontWeight: 'bold' },
  switchAuthMode: { marginBottom: 20 },
  switchAuthText: { textAlign: 'center', color: '#007AFF' },
  guestButton: { borderWidth: 1, borderColor: '#007AFF', padding: 15, borderRadius: 8 },
  guestButtonText: { textAlign: 'center', color: '#007AFF', fontSize: 16 },

  // User section
  userSection: { backgroundColor: '#f8f9fa', padding: 15 },
  userWelcome: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  userWelcomeText: { fontSize: 16, fontWeight: 'bold', color: '#2e7d32' },
  logoutButton: { backgroundColor: '#ff4444', paddingHorizontal: 12, paddingVertical: 6, borderRadius: 6 },
  logoutButtonText: { color: 'white', fontSize: 12, fontWeight: 'bold' },
  loginPrompt: { alignItems: 'center', padding: 10 },
  loginPromptText: { color: '#007AFF', fontSize: 14, fontWeight: 'bold' },

  // Enhanced product styles
  searchSection: { 
    flexDirection: 'row', 
    padding: 15, 
    backgroundColor: '#f8f9fa',
    gap: 10
  },
  searchInput: { 
    flex: 1, 
    borderWidth: 1, 
    borderColor: '#ddd', 
    borderRadius: 8, 
    paddingHorizontal: 12, 
    paddingVertical: 8 
  },
  filterButton: { 
    backgroundColor: '#007AFF', 
    paddingHorizontal: 15, 
    paddingVertical: 8, 
    borderRadius: 8 
  },
  filterButtonText: { color: 'white', fontWeight: 'bold' },

  productStats: { padding: 15, backgroundColor: '#e8f5e8' },
  productStatsText: { textAlign: 'center', color: '#2e7d32', fontWeight: 'bold' },

  loadingContainer: { padding: 40, alignItems: 'center' },
  loadingText: { marginTop: 10, color: '#666' },

  productCard: { 
    backgroundColor: 'white', 
    margin: 15, 
    padding: 20, 
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3
  },
  productHeader: { flexDirection: 'row', marginBottom: 12 },
  productImage: { fontSize: 40, marginRight: 15 },
  productInfo: { flex: 1 },
  productName: { fontSize: 18, fontWeight: 'bold', marginBottom: 5 },
  productPrice: { fontSize: 16, color: '#34C759', fontWeight: 'bold', marginBottom: 5 },
  productFabric: { fontSize: 14, color: '#666', marginBottom: 5 },
  productAvailable: { fontSize: 12, color: '#34C759' },
  productDescription: { fontSize: 14, color: '#666', marginBottom: 15, lineHeight: 20 },

  productActions: { flexDirection: 'row', gap: 10, marginBottom: 10 },
  customizeButton: { 
    flex: 2, 
    backgroundColor: '#007AFF', 
    padding: 12, 
    borderRadius: 8, 
    alignItems: 'center' 
  },
  customizeButtonText: { color: 'white', fontWeight: 'bold' },
  quickAddButton: { 
    flex: 1, 
    backgroundColor: '#34C759', 
    padding: 12, 
    borderRadius: 8, 
    alignItems: 'center' 
  },
  quickAddButtonText: { color: 'white', fontWeight: 'bold' },

  fabricStoryButton: { alignItems: 'center', padding: 8 },
  fabricStoryButtonText: { color: '#007AFF', fontSize: 14 },

  // Customization styles
  progressContainer: { padding: 15, backgroundColor: '#f8f9fa' },
  progressText: { fontSize: 14, fontWeight: 'bold', marginBottom: 8 },
  progressBar: { height: 4, backgroundColor: '#ddd', borderRadius: 2 },
  progressFill: { height: 4, backgroundColor: '#007AFF', borderRadius: 2 },

  customizationContent: { flex: 1 },
  customizationNavigation: { 
    flexDirection: 'row', 
    padding: 15, 
    borderTopWidth: 1, 
    borderTopColor: '#f0f0f0' 
  },
  navButton: { 
    flex: 1, 
    padding: 15, 
    borderRadius: 8, 
    alignItems: 'center', 
    marginHorizontal: 5 
  },
  nextButton: { backgroundColor: '#007AFF' },
  orderButton: { backgroundColor: '#34C759' },
  navButtonText: { color: 'white', fontWeight: 'bold' },

  stepContainer: { padding: 20 },
  stepTitle: { fontSize: 24, fontWeight: 'bold', marginBottom: 8 },
  stepSubtitle: { fontSize: 16, color: '#666', marginBottom: 20 },

  // Fabric selection
  fabricOption: { 
    borderWidth: 2, 
    borderColor: '#f0f0f0', 
    borderRadius: 12, 
    padding: 15, 
    marginBottom: 15 
  },
  selectedOption: { borderColor: '#007AFF', backgroundColor: '#f0f8ff' },
  fabricHeader: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 8 },
  fabricName: { fontSize: 18, fontWeight: 'bold' },
  fabricPrice: { fontSize: 16, color: '#34C759', fontWeight: 'bold' },
  fabricDescription: { fontSize: 14, color: '#666', marginBottom: 10 },
  selectedIndicator: { alignItems: 'center' },
  selectedText: { color: '#007AFF', fontWeight: 'bold' },

  // Color selection
  colorGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 15 },
  colorOption: { 
    width: '45%', 
    height: 120, 
    borderRadius: 12, 
    marginBottom: 15,
    overflow: 'hidden'
  },
  selectedColorOption: { borderWidth: 4, borderColor: '#007AFF' },
  colorOverlay: { 
    flex: 1, 
    backgroundColor: 'rgba(0,0,0,0.3)', 
    justifyContent: 'center', 
    alignItems: 'center' 
  },
  colorName: { fontSize: 16, fontWeight: 'bold', marginBottom: 5 },
  colorAvailability: { fontSize: 12 },

  // Fit selection
  virtualTryOnContainer: { 
    backgroundColor: '#e8f5e8', 
    padding: 15, 
    borderRadius: 12, 
    marginBottom: 20 
  },
  virtualTryOnTitle: { fontSize: 16, fontWeight: 'bold', marginBottom: 10 },
  fitScore: { fontSize: 18, fontWeight: 'bold', color: '#34C759', marginBottom: 10 },
  fitRecommendation: { fontSize: 14, color: '#2e7d32', marginBottom: 5 },

  fitOption: { 
    borderWidth: 2, 
    borderColor: '#f0f0f0', 
    borderRadius: 12, 
    padding: 15, 
    marginBottom: 15 
  },
  recommendedOption: { borderColor: '#34C759', backgroundColor: '#f8fff8' },
  fitHeader: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 8 },
  fitName: { fontSize: 18, fontWeight: 'bold' },
  recommendedBadge: { fontSize: 12, color: '#34C759', fontWeight: 'bold' },
  fitDescription: { fontSize: 14, color: '#666' },

  // Details selection
  detailSection: { marginBottom: 25 },
  detailTitle: { fontSize: 18, fontWeight: 'bold', marginBottom: 10 },
  detailOptions: { flexDirection: 'row', gap: 10 },
  detailButton: { 
    borderWidth: 1, 
    borderColor: '#ddd', 
    borderRadius: 8, 
    padding: 10, 
    alignItems: 'center' 
  },
  selectedDetail: { borderColor: '#007AFF', backgroundColor: '#f0f8ff' },
  detailButtonText: { fontSize: 14, fontWeight: 'bold' },

  monogramInput: { 
    borderWidth: 1, 
    borderColor: '#ddd', 
    borderRadius: 8, 
    padding: 12, 
    fontSize: 16, 
    textAlign: 'center' 
  },
  instructionsInput: { 
    borderWidth: 1, 
    borderColor: '#ddd', 
    borderRadius: 8, 
    padding: 12, 
    fontSize: 14, 
    height: 80 
  },

  // Review step
  reviewCard: { backgroundColor: 'white', borderRadius: 12, padding: 20, marginBottom: 20 },
  reviewProductName: { fontSize: 22, fontWeight: 'bold', marginBottom: 20, textAlign: 'center' },
  reviewSection: { marginBottom: 20 },
  reviewSectionTitle: { fontSize: 18, fontWeight: 'bold', marginBottom: 10 },
  reviewItem: { fontSize: 14, marginBottom: 8, paddingLeft: 10 },

  priceBreakdown: { 
    borderTopWidth: 1, 
    borderTopColor: '#f0f0f0', 
    paddingTop: 15, 
    marginTop: 15 
  },
  priceTitle: { fontSize: 18, fontWeight: 'bold', marginBottom: 10 },
  priceRow: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 8 },
  priceLabel: { fontSize: 14, color: '#666' },
  priceValue: { fontSize: 14, fontWeight: 'bold' },
  totalRow: { borderTopWidth: 1, borderTopColor: '#f0f0f0', paddingTop: 8, marginTop: 8 },
  totalLabel: { fontSize: 18, fontWeight: 'bold' },
  totalValue: { fontSize: 18, fontWeight: 'bold', color: '#34C759' },

  // Orders styles
  loginRequired: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: 40 },
  loginRequiredTitle: { fontSize: 24, fontWeight: 'bold', marginBottom: 10 },
  loginRequiredText: { fontSize: 16, color: '#666', marginBottom: 20, textAlign: 'center' },
  loginRequiredButton: { backgroundColor: '#007AFF', padding: 15, borderRadius: 8 },
  loginRequiredButtonText: { color: 'white', fontWeight: 'bold' },

  ordersContainer: { padding: 15 },
  emptyOrders: { alignItems: 'center', padding: 40 },
  emptyOrdersIcon: { fontSize: 60, marginBottom: 15 },
  emptyOrdersTitle: { fontSize: 20, fontWeight: 'bold', marginBottom: 10 },
  emptyOrdersText: { fontSize: 16, color: '#666', marginBottom: 20, textAlign: 'center' },

  orderCard: { 
    backgroundColor: 'white', 
    borderRadius: 12, 
    padding: 20, 
    marginBottom: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3
  },
  orderHeader: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 10 },
  orderId: { fontSize: 16, fontWeight: 'bold' },
  orderStatus: { fontSize: 14, color: '#007AFF', fontWeight: 'bold' },
  orderProduct: { fontSize: 16, marginBottom: 5 },
  orderAmount: { fontSize: 18, fontWeight: 'bold', color: '#34C759', marginBottom: 5 },
  orderDate: { fontSize: 14, color: '#666', marginBottom: 15 },
  trackButton: { backgroundColor: '#007AFF', padding: 12, borderRadius: 8, alignItems: 'center' },
  trackButtonText: { color: 'white', fontWeight: 'bold' },

  // Modal styles
  modalContainer: { flex: 1, backgroundColor: 'white' },
  modalHeader: { 
    flexDirection: 'row', 
    justifyContent: 'space-between', 
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0'
  },
  modalTitle: { fontSize: 18, fontWeight: 'bold' },
  modalContent: { flex: 1, padding: 20 },
  modalFooter: { 
    flexDirection: 'row', 
    padding: 20, 
    gap: 10,
    borderTopWidth: 1,
    borderTopColor: '#f0f0f0'
  },
  closeButtonText: { fontSize: 18, color: '#666' },

  fabricStoryText: { fontSize: 16, lineHeight: 24, marginBottom: 20 },
  fabricProperties: { marginBottom: 20 },
  fabricPropertiesTitle: { fontSize: 18, fontWeight: 'bold', marginBottom: 10 },
  propertyRow: { flexDirection: 'row', marginBottom: 8 },
  propertyLabel: { fontSize: 14, fontWeight: 'bold', width: 100 },
  propertyValue: { fontSize: 14, flex: 1 },
  artisanSpotlight: { backgroundColor: '#f8f9fa', padding: 15, borderRadius: 12 },
  artisanTitle: { fontSize: 16, fontWeight: 'bold', marginBottom: 10 },
  artisanText: { fontSize: 14, lineHeight: 20 },

  // Keep existing styles for other components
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
  exploreButton: {
    backgroundColor: '#8E44AD'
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
  sizeReminderSubtext: {
    fontSize: 12,
    color: '#4caf50',
    marginTop: 4
  },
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
  processingState: { 
    backgroundColor: 'white', 
    padding: 20, 
    borderRadius: 12,
    alignItems: 'center',
    margin: 20,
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
    textAlign: 'center'
  },
  errorState: {
    backgroundColor: '#fff5f5',
    padding: 20,
    borderRadius: 12,
    alignItems: 'center',
    margin: 20,
    borderWidth: 1,
    borderColor: '#fed7d7'
  },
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
    borderRadius: 8
  },
  retryButtonText: {
    color: 'white',
    fontSize: 14,
    fontWeight: 'bold'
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
  guidelineSection: {
    marginVertical: 15
  },
  guidelineTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1a1a1a',
    marginBottom: 10
  },
  guidelineText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
    paddingLeft: 10
  },
  primaryModalButton: {
    flex: 1,
    backgroundColor: '#007AFF',
    padding: 15,
    borderRadius: 8,
    alignItems: 'center'
  },
  secondaryButton: {
    flex: 1,
    backgroundColor: '#f0f0f0',
    padding: 15,
    borderRadius: 8,
    alignItems: 'center'
  },
  secondaryButtonText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#666'
  },
  productsContainer: { flex: 1 }
});
