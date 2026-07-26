// Dynamic Navigation Renderer for FarmSaathi
function renderNav(activeKey = '') {
  const user = typeof Auth !== 'undefined' ? Auth.currentUser() : null;
  const isFarmer = user ? user.role === 'farmer' : false;
  const cartCount = typeof Cart !== 'undefined' ? Cart.get().reduce((sum, item) => sum + item.quantity_kg, 0) : 0;

  // Header Rendering
  const headerElem = document.getElementById('site-header');
  if (headerElem) {
    headerElem.innerHTML = `
      <div class="tricolor-strip"></div>
      <header class="site-header">
        <div class="header-inner">
          <a href="/" class="logo">
            <div class="logo-icon"><i data-lucide="sprout" width="22" height="22"></i></div>
            FarmSaathi
          </a>

            <nav class="main-nav">
  <a href="/" class="${activeKey === 'home' ? 'active' : ''}">Home</a>
  ${isFarmer ? `
    <a href="/dashboard" class="${activeKey === 'dashboard' ? 'active' : ''}">Dashboard</a>
    <a href="/sell-produce" class="${activeKey === 'sell-produce' || activeKey === 'marketplace' ? 'active' : ''}">Sell Produce</a>
    <a href="/farmer/orders" class="${activeKey === 'farmer-orders' ? 'active' : ''}">Received Orders</a>
  ` : `
    <a href="/marketplace" class="${activeKey === 'marketplace' ? 'active' : ''}">Marketplace</a>
  `}
  <a href="/mandi-rates" class="${activeKey === 'mandi-rates' ? 'active' : ''}">Mandi Rates</a>

  <a href="/weather" class="${activeKey === 'weather' ? 'active' : ''}">Weather</a>
  <a href="/blog" class="${activeKey === 'blog' ? 'active' : ''}">Blog</a>
  <a href="/schemes" class="${activeKey === 'schemes' ? 'active' : ''}">Schemes</a>
  <a href="/faq" class="${activeKey === 'faq' ? 'active' : ''}">FAQ</a>
  <a href="/about" class="${activeKey === 'about' ? 'active' : ''}">About</a>
</nav>
          </nav>

          <div class="header-actions">
            ${!isFarmer ? `
              <a href="/cart" class="icon-btn" title="Cart">
                <i data-lucide="shopping-cart" width="18" height="18"></i>
                ${cartCount > 0 ? `<span class="badge-count">${cartCount}</span>` : ''}
              </a>
            ` : ''}

            ${user ? `
              <div class="dropdown" id="userDropdown">
                <button class="icon-btn" onclick="document.getElementById('userDropdown').classList.toggle('open')">
                  <i data-lucide="user" width="18" height="18"></i>
                </button>
                <div class="dropdown-menu">
                  <div style="padding: 8px 12px; font-weight:600; border-bottom:1px solid var(--border); font-size:13px;">
                    ${user.full_name || 'User'}<br>
                    <span class="text-muted" style="font-size:11px; font-weight:normal;">${isFarmer ? '🚜 Farmer' : '🛒 Customer'}</span>
                  </div>
                  <a href="/dashboard"><i data-lucide="layout-dashboard" width="16" height="16"></i> Dashboard</a>
                  <a href="/profile"><i data-lucide="user-check" width="16" height="16"></i> Profile</a>
                  ${isFarmer ? `
                    <a href="/sell-produce"><i data-lucide="sprout" width="16" height="16"></i> Sell Produce</a>
                    <a href="/farmer/orders"><i data-lucide="package" width="16" height="16"></i> Received Orders</a>
                  ` : `
                    <a href="/orders"><i data-lucide="package" width="16" height="16"></i> My Orders</a>
                  `}
                  <button onclick="Auth.logout()"><i data-lucide="log-out" width="16" height="16"></i> Logout</button>
                </div>
              </div>
            ` : `
              <a href="/login" class="btn btn-outline btn-sm">Login</a>
              <a href="/signup" class="btn btn-primary btn-sm">Sign Up</a>
            `}
          </div>
        </div>
      </header>
    `;
  }

  // Footer Rendering
  const footerElem = document.getElementById('site-footer');
  if (footerElem) {
    footerElem.innerHTML = `
      <footer class="site-footer">
        <div class="container">
          <div class="footer-grid">
            <div>
              <div class="logo" style="color:#fff; margin-bottom:12px;">
                <div class="logo-icon" style="background:#fff; color:var(--primary);"><i data-lucide="sprout" width="22" height="22"></i></div>
                FarmSaathi
              </div>
              <p style="font-size:13.5px; opacity:0.85;">Empowering farmers with fair mandi prices, direct customer sales, and smart crop care.</p>
            </div>
            <div>
              <h4>Marketplace</h4>
              <a href="/marketplace">Buy Produce</a>
              <a href="/sell-produce">Sell Produce</a>
              <a href="/mandi-rates">Mandi Rates</a>
              <a href="/orders">My Orders</a>
            </div>
            <div>
              <h4>Smart Tools</h4>
              <a href="/crop-doctor">Crop Doctor</a>
              <a href="/weather">Weather Forecast</a>
              <a href="/mandi-map">Mandi Map</a>
              <a href="/storage-advisor">Storage Advisor</a>
            </div>
            <div>
              <h4>Account & Support</h4>
              <a href="/profile">My Profile</a>
              <a href="/community">Farmer Forum</a>
              <a href="/schemes">Govt Schemes</a>
              <a href="/login">Account Login</a>
            </div>
          </div>
          <div class="footer-bottom">
            © 2026 FarmSaathi. Built for Indian Agriculture.
          </div>
        </div>
      </footer>
    `;
  }

  // Bottom Nav Rendering for Mobile
  const bottomNavElem = document.getElementById('bottom-nav');
  if (bottomNavElem) {
    bottomNavElem.innerHTML = `
      <div class="bottom-nav">
        <div class="bottom-nav-inner">
          <a href="/" class="${activeKey === 'home' ? 'active' : ''}">
            <i data-lucide="home" width="20" height="20"></i>
            <span>Home</span>
          </a>
          ${isFarmer ? `
            <a href="/sell-produce" class="${activeKey === 'sell-produce' ? 'active' : ''}">
              <i data-lucide="sprout" width="20" height="20"></i>
              <span>Sell</span>
            </a>
            <a href="/farmer/orders" class="${activeKey === 'farmer-orders' ? 'active' : ''}">
              <i data-lucide="package" width="20" height="20"></i>
              <span>Orders</span>
            </a>
          ` : `
            <a href="/marketplace" class="${activeKey === 'marketplace' ? 'active' : ''}">
              <i data-lucide="shopping-basket" width="20" height="20"></i>
              <span>Shop</span>
            </a>
            <a href="/orders" class="${activeKey === 'orders' ? 'active' : ''}">
              <i data-lucide="package" width="20" height="20"></i>
              <span>Orders</span>
            </a>
          `}
          <a href="/dashboard" class="${activeKey === 'dashboard' ? 'active' : ''}">
            <i data-lucide="layout-dashboard" width="20" height="20"></i>
            <span>Dashboard</span>
          </a>
        </div>
      </div>
    `;
  }

  if (window.lucide) {
    lucide.createIcons();
  }
}
