import React, { useState, useRef, useCallback, useEffect } from 'react';

// Camera Modal Component - FIXED VERSION
const CameraModal = ({ 
  showCamera, 
  stopCamera, 
  capturePhoto, 
  isMobile,
  stream 
}) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Setup video stream when modal opens
  useEffect(() => {
    const setupVideo = async () => {
      if (showCamera && stream && videoRef.current) {
        try {
          console.log('🎥 Setting up video stream...');
          
          const video = videoRef.current;
          
          // Reset video element
          video.srcObject = null;
          
          // Set stream
          video.srcObject = stream;
          
          // Set video attributes for mobile compatibility
          video.setAttribute('autoplay', 'true');
          video.setAttribute('playsinline', 'true'); // Critical for iOS
          video.setAttribute('muted', 'true');
          
          // Wait for metadata to load
          video.onloadedmetadata = () => {
            console.log('📹 Video metadata loaded:', {
              videoWidth: video.videoWidth,
              videoHeight: video.videoHeight
            });
            
            video.play().then(() => {
              console.log('▶️ Video playing successfully');
            }).catch(error => {
              console.error('❌ Video play failed:', error);
            });
          };

          // Handle video errors
          video.onerror = (error) => {
            console.error('❌ Video error:', error);
          };
          
          // Force play after a short delay
          setTimeout(() => {
            if (video.paused) {
              video.play().catch(console.error);
            }
          }, 100);
          
        } catch (error) {
          console.error('❌ Video setup failed:', error);
        }
      }
    };

    setupVideo();
  }, [showCamera, stream]);

  const handleCapturePhoto = useCallback(() => {
    if (!videoRef.current || !canvasRef.current) {
      console.error('❌ Video or canvas not available');
      return;
    }
    
    const video = videoRef.current;
    const canvas = canvasRef.current;
    
    console.log('📸 Capturing photo...', {
      videoWidth: video.videoWidth,
      videoHeight: video.videoHeight,
      videoPaused: video.paused
    });
    
    if (video.videoWidth === 0 || video.videoHeight === 0) {
      console.error('❌ Video dimensions are zero');
      alert('Camera not ready. Please wait a moment and try again.');
      return;
    }
    
    const context = canvas.getContext('2d');
    if (!context) return;
    
    // Set canvas dimensions to match video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw video frame to canvas
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Convert to blob and create file
    canvas.toBlob((blob) => {
      if (blob) {
        const timestamp = Date.now();
        const deviceType = isMobile ? 'mobile' : 'desktop';
        const file = new File([blob], `camera-capture-${deviceType}-${timestamp}.jpg`, { type: 'image/jpeg' });
        
        console.log('✅ Photo captured successfully:', {
          filename: file.name,
          size: file.size,
          dimensions: `${canvas.width}x${canvas.height}`
        });
        
        capturePhoto(file);
      }
    }, 'image/jpeg', 0.9);
  }, [capturePhoto, isMobile]);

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
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            backgroundColor: 'black'
          }}
          autoPlay
          playsInline
          muted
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
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '14px', lineHeight: '20px' }}>
            {isMobile 
              ? "📐 Stand 6-8 feet away\n🧍 Face the camera\n💡 Good lighting\n🤳 Have someone help or use a stand"
              : "📐 Stand 6-8 feet away\n🧍 Face the camera\n💡 Make sure lighting is good"
            }
          </div>
        </div>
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
          onClick={handleCapturePhoto}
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

export default CameraModal;
