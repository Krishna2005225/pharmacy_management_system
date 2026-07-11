const API_BASE = '/api';

function getToken() {
    return localStorage.getItem('pharmacy_token');
}

function setToken(token) {
    localStorage.setItem('pharmacy_token', token);
}

function removeToken() {
    localStorage.removeItem('pharmacy_token');
    localStorage.removeItem('pharmacy_user');
}

function getUser() {
    const u = localStorage.getItem('pharmacy_user');
    return u ? JSON.parse(u) : null;
}

function setUser(user) {
    localStorage.setItem('pharmacy_user', JSON.stringify(user));
}

function isLoggedIn() {
    return !!getToken();
}

function isAdmin() {
    const u = getUser();
    return u && u.role === 'admin';
}

function authHeaders() {
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getToken()}`
    };
}

async function apiGet(url) {
    const res = await fetch(API_BASE + url, { headers: isLoggedIn() ? authHeaders() : {} });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
}

async function apiPost(url, body) {
    const res = await fetch(API_BASE + url, {
        method: 'POST',
        headers: isLoggedIn() ? authHeaders() : { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
}

async function apiPut(url, body) {
    const res = await fetch(API_BASE + url, {
        method: 'PUT',
        headers: authHeaders(),
        body: body ? JSON.stringify(body) : undefined
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
}

async function apiDelete(url) {
    const res = await fetch(API_BASE + url, {
        method: 'DELETE',
        headers: authHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
}

function showToast(msg, type = 'success') {
    let c = document.querySelector('.toast-container');
    if (!c) {
        c = document.createElement('div');
        c.className = 'toast-container';
        document.body.appendChild(c);
    }
    const t = document.createElement('div');
    t.className = `toast toast-${type}`;
    t.textContent = msg;
    c.appendChild(t);
    setTimeout(() => t.remove(), 3500);
}

function formatPrice(p) {
    return '₹' + Number(p).toFixed(0);
}

function medImage(image, size) {
    size = size || 180;
    if (image) {
        return `<img src="${image}" style="width:100%;height:${size}px;object-fit:cover;" alt="Medicine">`;
    }
    return `<div style="width:100%;height:${size}px;background:linear-gradient(135deg,#e0f2fe,#dcfce7);display:flex;align-items:center;justify-content:center;">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#0d9488" stroke-width="1.5"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10h-4v4h-2v-4H7v-2h4V7h2v4h4v2z"/></svg>
    </div>`;
}

function renderMedCard(m) {
    return `<div class="card med-card" onclick="window.location.href='/medicines/${m.id}/'">
        <div class="med-image">${medImage(m.image, 180)}</div>
        <div class="med-info">
            <span class="med-category">${m.category || 'General'}</span>
            <div class="med-name">${m.medicineName}</div>
            <div class="med-brand">${m.brand}</div>
            <div class="med-price">${formatPrice(m.price)}</div>
            <div class="med-stock ${m.stock < 20 ? 'low' : ''}">${m.stock < 20 ? 'Low Stock - ' + m.stock : m.stock + ' in stock'}</div>
        </div>
        <div class="med-actions">
            <button class="btn btn-primary btn-sm btn-block" onclick="event.stopPropagation(); addToCartMed('${m.id}')">Add to Cart</button>
        </div>
    </div>`;
}

async function addToCartMed(id) {
    if (!requireAuth()) return;
    try {
        await apiPost('/cart/add/', { medicineId: id, quantity: 1 });
        showToast('Added to cart!');
        updateCartCount();
    } catch (e) { showToast(e.message, 'error'); }
}

function renderNavbar() {
    const nav = document.getElementById('navbar');
    if (!nav) return;
    const u = getUser();
    let links = `<a href="/" class="hide-mobile">Home</a>
                 <a href="/medicines/" class="hide-mobile">Medicines</a>`;

    if (u) {
        links += `<a href="/cart/" class="nav-cart hide-mobile">
                    <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 100 4 2 2 0 000-4z"/></svg>
                    <span id="nav-cart-count" class="cart-count" style="display:none">0</span>
                  </a>`;
        if (u.role === 'admin') {
            links += `<a href="/admin-dashboard/">Dashboard</a>`;
        } else {
            links += `<a href="/orders/" class="hide-mobile">Orders</a>`;
        }
        links += `<div class="nav-user"><div class="avatar">${u.name.charAt(0).toUpperCase()}</div>${u.name}</div>`;
        links += `<a href="/profile/">Profile</a>`;
        links += `<button onclick="doLogout()">Logout</button>`;
    } else {
        links += `<a href="/login/">Login</a>`;
        links += `<a href="/register/" class="btn btn-primary btn-sm">Sign Up</a>`;
    }
    nav.innerHTML = `<div class="nav-container">
        <a href="/" class="logo">
            <svg viewBox="0 0 24 24" fill="currentColor"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10h-4v4h-2v-4H7v-2h4V7h2v4h4v2z"/></svg>
            MedStore
        </a>
        <div class="nav-links">${links}</div>
    </div>`;
    updateCartCount();
}

async function updateCartCount() {
    if (!isLoggedIn() || isAdmin()) return;
    try {
        const data = await apiGet('/cart/');
        const count = data.cart ? data.cart.items.length : 0;
        const el = document.getElementById('nav-cart-count');
        if (el) {
            el.textContent = count;
            el.style.display = count > 0 ? 'flex' : 'none';
        }
    } catch (e) { /* ignore */ }
}

function doLogout() {
    apiPost('/logout/').catch(() => {});
    removeToken();
    window.location.href = '/login/';
}

function requireAuth() {
    if (!isLoggedIn()) { window.location.href = '/login/'; return false; }
    return true;
}

function requireAdmin() {
    if (!isLoggedIn() || !isAdmin()) { window.location.href = '/'; return false; }
    return true;
}

function requireCustomer() {
    if (!isLoggedIn() || isAdmin()) { window.location.href = '/'; return false; }
    return true;
}

function $(sel) { return document.querySelector(sel); }
function $$(sel) { return document.querySelectorAll(sel); }

document.addEventListener('DOMContentLoaded', renderNavbar);
