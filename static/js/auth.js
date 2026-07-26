// Authentication management talking to Flask backend
const Auth = {
  KEY: 'FarmSaathi_user',

  currentUser() {
    try {
      return JSON.parse(localStorage.getItem(this.KEY)) || null;
    } catch (e) {
      return null;
    }
  },

  async login(credentials) {
    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(credentials)
      });
      const data = await res.json();
      if (res.ok && data.user) {
        localStorage.setItem(this.KEY, JSON.stringify(data.user));
        return { user: data.user };
      } else {
        return { error: data.error || 'Login failed' };
      }
    } catch (err) {
      return { error: 'Network or server error' };
    }
  },

  async signup(details) {
    try {
      const res = await fetch('/api/auth/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(details)
      });
      const data = await res.json();
      if (res.ok && data.user) {
        localStorage.setItem(this.KEY, JSON.stringify(data.user));
        return { user: data.user };
      } else {
        return { error: data.error || 'Signup failed' };
      }
    } catch (err) {
      return { error: 'Network or server error' };
    }
  },

  async logout() {
    localStorage.removeItem(this.KEY);
    await fetch('/api/auth/logout', { method: 'POST' }).catch(() => {});
    window.location.href = '/login';
  },

  requireLogin() {
    const user = this.currentUser();
    if (!user) {
      window.location.href = '/login';
      return false;
    }
    return true;
  },

  requireRole(role) {
    const user = this.currentUser();
    if (!user) {
      window.location.href = '/login';
      return false;
    }
    if (user.role !== role) {
      window.location.href = '/dashboard';
      return false;
    }
    return true;
  }
};
