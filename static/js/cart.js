// Cart management using localStorage + backend synchronization
const Cart = {
  KEY: 'FarmSaathi_cart',
  get() {
    try {
      return JSON.parse(localStorage.getItem(this.KEY)) || [];
    } catch (e) {
      return [];
    }
  },
  save(items) {
    localStorage.setItem(this.KEY, JSON.stringify(items));
    // Also sync to server if logged in
    fetch('/api/cart/sync', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items: items })
    }).catch(() => {});
  },
  add(item) {
    const items = this.get();
    const existing = items.find(i => i.listing_id === item.listing_id);
    if (existing) {
      existing.quantity_kg += item.quantity_kg;
    } else {
      items.push(item);
    }
    this.save(items);
  },
  updateQty(listing_id, newQty) {
    let items = this.get();
    if (newQty <= 0) {
      items = items.filter(i => i.listing_id !== listing_id);
    } else {
      const item = items.find(i => i.listing_id === listing_id);
      if (item) item.quantity_kg = newQty;
    }
    this.save(items);
  },
  remove(listing_id) {
    const items = this.get().filter(i => i.listing_id !== listing_id);
    this.save(items);
  },
  clear() {
    localStorage.removeItem(this.KEY);
    fetch('/api/cart/clear', { method: 'POST' }).catch(() => {});
  },
  count() {
    return this.get().reduce((sum, item) => sum + item.quantity_kg, 0);
  },
  subtotal() {
    return this.get().reduce((sum, item) => sum + (item.price_per_kg * item.quantity_kg), 0);
  }
};
