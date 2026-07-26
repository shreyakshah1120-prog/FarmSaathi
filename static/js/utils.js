// Utility functions for FarmSaathi
function formatPrice(amount) {
  if (amount === undefined || amount === null || isNaN(amount)) return '₹0';
  return '₹' + Number(amount).toLocaleString('en-IN');
}

function calculateDeliveryFee(distanceKm, config) {
  const baseDist = 5;
  const baseFee = 60;
  const perKmRate = 10;
  if (distanceKm <= baseDist) return baseFee;
  return baseFee + Math.round((distanceKm - baseDist) * perKmRate);
}

function generateOTP() {
  return Math.floor(100000 + Math.random() * 900000).toString();
}

function timeAgo(dateString) {
  if (!dateString) return 'recently';
  const date = new Date(dateString);
  const now = new Date();
  const seconds = Math.floor((now - date) / 1000);
  if (seconds < 60) return 'just now';
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

function stockImageFor(cropName) {
  const images = {
    'Tomato': 'https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400',
    'Onion': 'https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400',
    'Potato': 'https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400',
    'Brinjal': 'https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=400',
    'Okra': 'https://images.unsplash.com/photo-1425543103986-22abb7d7e8d2?w=400',
    'Cauliflower': 'https://images.unsplash.com/photo-1568584711075-3d021a7c3ca3?w=400',
    'Wheat': 'https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400',
    'Rice': 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400',
    'Cotton': 'https://images.unsplash.com/photo-1595273670150-bd0c3c392e46?w=400',
    'Groundnut': 'https://images.unsplash.com/photo-1567892899233-0d1170dcb5d6?w=400'
  };
  return images[cropName] || 'https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400';
}
