// Database client API wrapper interacting with Flask SQLAlchemy backend
const DB = {
  user: {
    async getProfile() {
      try {
        const res = await fetch('/api/user/profile');
        return await res.json();
      } catch (e) { return { error: 'Failed to fetch profile' }; }
    },
    async updateProfile(data) {
      try {
        const res = await fetch('/api/user/profile', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data)
        });
        return await res.json();
      } catch (e) { return { error: 'Failed to update profile' }; }
    }
  },

  listings: {
    async getActive() {
      try {
        const res = await fetch('/api/produce');
        return await res.json();
      } catch (e) { return []; }
    },
    async getByFarmer(farmerId) {
      try {
        const res = await fetch(`/api/produce?farmer_id=${farmerId}`);
        return await res.json();
      } catch (e) { return []; }
    },
    async getById(id) {
      try {
        const res = await fetch(`/api/produce/${id}`);
        return await res.json();
      } catch (e) { return null; }
    },
    async create(data) {
      const res = await fetch('/api/produce', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      });
      return await res.json();
    },
    async update(id, data) {
      const res = await fetch(`/api/produce/${id}/update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      });
      return await res.json();
    },
    async delete(id) {
      const res = await fetch(`/api/produce/${id}/delete`, {
        method: 'POST'
      });
      return await res.json();
    }
  },

  orders: {
    async getByCustomer(customerId) {
      try {
        const res = await fetch(`/api/orders?customer_id=${customerId}`);
        return await res.json();
      } catch (e) { return []; }
    },
    async getForFarmer(farmerId) {
      try {
        const res = await fetch(`/api/farmer/orders?farmer_id=${farmerId}`);
        return await res.json();
      } catch (e) { return []; }
    },
    async create(orderData, itemsData) {
      const res = await fetch('/api/orders/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ order: orderData, items: itemsData })
      });
      return await res.json();
    },
    async updateStatus(orderId, status) {
      const res = await fetch(`/api/orders/${orderId}/status`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: status })
      });
      return await res.json();
    }
  },

  prices: {
    crops() {
      return ['Tomato', 'Onion', 'Potato', 'Brinjal', 'Okra', 'Cauliflower', 'Wheat', 'Rice', 'Cotton', 'Groundnut'];
    },
    async getRecent(limit = 300) {
      try {
        const res = await fetch(`/api/mandi-rates?limit=${limit}`);
        return await res.json();
      } catch (e) { return []; }
    }
  },

  markets: {
    async getAll() {
      try {
        const res = await fetch('/api/markets');
        return await res.json();
      } catch (e) {
        return [
          { id: 'm1', name: 'Vadodara Mandi', district: 'Vadodara' },
          { id: 'm2', name: 'Anand APMC', district: 'Anand' },
          { id: 'm3', name: 'Rajkot Market Yard', district: 'Rajkot' },
          { id: 'm4', name: 'Ahmedabad APMC', district: 'Ahmedabad' },
          { id: 'm5', name: 'Surat Grain Market', district: 'Surat' }
        ];
      }
    }
  },

  notifications: {
    async getByUser(userId, limit = 5) {
      try {
        const res = await fetch(`/api/notifications?user_id=${userId}&limit=${limit}`);
        return await res.json();
      } catch (e) { return []; }
    },
    async create(data) {
      try {
        const res = await fetch('/api/notifications', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data)
        });
        return await res.json();
      } catch (e) { return { success: false }; }
    }
  },

  deliveryConfig: {
    async get() {
      return [
        { min_dist: 0, max_dist: 5, fee: 60 },
        { min_dist: 5, max_dist: 10, fee: 110 },
        { min_dist: 10, max_dist: 20, fee: 210 }
      ];
    }
  }
};
