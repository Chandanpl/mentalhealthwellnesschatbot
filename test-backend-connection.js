// Simple test script to check if backend is running
const API_BASE_URL = 'http://localhost:8001';

async function testBackendConnection() {
  console.log('🔍 Testing backend connection...');
  
  try {
    // Test health endpoint
    const response = await fetch(`${API_BASE_URL}/health`);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Backend is running!');
      console.log('📊 Status:', data);
    } else {
      console.log('❌ Backend responded with error:', response.status);
    }
  } catch (error) {
    console.log('❌ Cannot connect to backend:', error.message);
    console.log('💡 Make sure the backend is running on http://localhost:8000');
    console.log('🚀 Start it with: python start-backend.py');
  }
}

// Test API endpoints
async function testAPIEndpoints() {
  console.log('\n🔍 Testing API endpoints...');
  
  const endpoints = [
    '/',
    '/health',
    '/api/ai/models',
    '/api/speech/supported-languages'
  ];
  
  for (const endpoint of endpoints) {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`);
      console.log(`${response.ok ? '✅' : '❌'} ${endpoint} - ${response.status}`);
    } catch (error) {
      console.log(`❌ ${endpoint} - Connection failed`);
    }
  }
}

// Run tests
testBackendConnection().then(() => {
  testAPIEndpoints();
});
