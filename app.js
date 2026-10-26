/* ==============================================================
   MedBot App Logic - Dark Sidebar Theme
   ============================================================== */

let currentTab = 'dashboard';
let statusInterval = null;

/* ── DOM ELEMENTS ────────────────────────────────────────────── */

// Navigation
const navItems = document.querySelectorAll('.nav-item');
const pages = document.querySelectorAll('.page');
const pageTitle = document.getElementById('page-title');
const sidebar = document.getElementById('sidebar');
const menuToggle = document.getElementById('menu-toggle');

// Create mobile overlay
const overlay = document.createElement('div');
overlay.className = 'sidebar-overlay';
document.body.appendChild(overlay);

// Topbar & Sidebar Status
const sidebarConnDot = document.querySelector('.conn-dot');
const sidebarConnText = document.getElementById('conn-text');
const topWifi = document.getElementById('top-wifi');
const topBatt = document.getElementById('top-batt');
const sidebarDate = document.getElementById('sidebar-date');
const sidebarTime = document.getElementById('sidebar-time');

// Dashboard Cards
const dState = document.getElementById('d-state');
const dDest = document.getElementById('d-dest');
const dTray = document.getElementById('d-tray');
const dLock = document.getElementById('d-lock');

// Resources
const rCpuVal = document.getElementById('val-cpu');
const rCpuBar = document.getElementById('bar-cpu');
const rRamVal = document.getElementById('val-ram');
const rRamBar = document.getElementById('bar-ram');
const rTempVal = document.getElementById('val-temp');
const rTempBar = document.getElementById('bar-temp');
const rDiskVal = document.getElementById('val-disk');
const rDiskBar = document.getElementById('bar-disk');
const dAlerts = document.getElementById('d-alerts');

// Telemetry Table
const sSys = document.getElementById('s-sys');
const sMov = document.getElementById('s-mov');
const sDest = document.getElementById('s-dest');
const sTray = document.getElementById('s-tray');
const sObs = document.getElementById('s-obs');
const sRfid = document.getElementById('s-rfid');
const sUid = document.getElementById('s-uid');
const sLock = document.getElementById('s-lock');
const sSpk = document.getElementById('s-spk');
const sRx = document.getElementById('s-rx');
const sTx = document.getElementById('s-tx');

// Manual Control
const manualToggle = document.getElementById('manual-toggle');
const joyPad = document.getElementById('joy-pad');
const joyBtns = document.querySelectorAll('.jbtn');
const mMode = document.getElementById('m-mode');
const mCmd = document.getElementById('m-cmd');
const mTx = document.getElementById('m-tx');

/* ── INITIALIZATION ──────────────────────────────────────────── */

document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initManualControl();
    startClock();
    startStatusPolling();
    fetchHistory();
    fetchLogs();
});

/* ── NAVIGATION & UI ─────────────────────────────────────────── */

function initNavigation() {
    navItems.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const target = btn.getAttribute('data-target');
            
            // Update active state
            navItems.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Switch page
            pages.forEach(p => p.classList.remove('active'));
            document.getElementById('pg-' + target).classList.add('active');
            
            // Update title
            pageTitle.textContent = btn.textContent.trim();
            currentTab = target;

            // Close mobile menu
            closeMenu();
        });
    });

    menuToggle.addEventListener('click', () => {
        sidebar.classList.add('open');
        overlay.classList.add('show');
    });

    overlay.addEventListener('click', closeMenu);
}

function closeMenu() {
    sidebar.classList.remove('open');
    overlay.classList.remove('show');
}

function startClock() {
    setInterval(() => {
        const now = new Date();
        sidebarDate.textContent = now.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        sidebarTime.textContent = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }, 1000);
}

function toggleFS(imgId) {
    const img = document.getElementById(imgId);
    if (!document.fullscreenElement) {
        if (img.requestFullscreen) img.requestFullscreen();
        else if (img.webkitRequestFullscreen) img.webkitRequestFullscreen();
    } else {
        if (document.exitFullscreen) document.exitFullscreen();
        else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
    }
}

function showToast(msg, type = 'info') {
    const toasts = document.getElementById('toasts');
    const t = document.createElement('div');
    t.className = `toast toast-${type}`;
    
    let icon = 'ph-info';
    if(type === 'error') icon = 'ph-x-circle';
    if(type === 'warning') icon = 'ph-warning';

    t.innerHTML = `<i class="ph ${icon}"></i> <span>${msg}</span>`;
    toasts.appendChild(t);
    
    setTimeout(() => {
        t.style.opacity = '0';
        t.style.transform = 'translateY(12px)';
        setTimeout(() => t.remove(), 250);
    }, 3000);
}

/* ── STATUS POLLING ──────────────────────────────────────────── */

function startStatusPolling() {
    fetchStatus();
    statusInterval = setInterval(fetchStatus, 1000);
}

async function fetchStatus() {
    try {
        const res = await fetch('/api/status');
        if (!res.ok) throw new Error('Network error');
        const data = await res.json();
        
        // Update connection state
        sidebarConnDot.classList.add('online');
        sidebarConnText.textContent = 'System Online';
        
        updateDashboard(data);
        updateTelemetry(data);
        
    } catch (err) {
        sidebarConnDot.classList.remove('online');
        sidebarConnText.textContent = 'Disconnected';
        console.error('Status fetch error:', err);
    }
}

function updateDashboard(data) {
    const stats = data.system_stats || {};
    
    // Topbar
    topBatt.textContent = `${data.battery || 0}%`;
    topWifi.textContent = `${data.wifi_signal || 0} dBm`;

    // State Cards
    dState.textContent = data.running_status || 'Unknown';
    dDest.textContent = data.destination || 'None';
    dTray.textContent = data.tray_status || 'Unknown';
    dLock.textContent = data.lock_status || 'Unknown';

    // Resources
    const cpu = stats.cpu_percent || 0;
    rCpuVal.textContent = `${cpu}%`;
    rCpuBar.style.width = `${cpu}%`;
    
    const ram = stats.ram_percent || 0;
    rRamVal.textContent = `${ram}%`;
    rRamBar.style.width = `${ram}%`;
    
    const temp = stats.temperature || 0;
    rTempVal.textContent = `${temp}°C`;
    rTempBar.style.width = `${Math.min(100, (temp/80)*100)}%`;
    if(temp > 70) rTempBar.className = 'res-bar bg-red';
    else if(temp > 60) rTempBar.className = 'res-bar bg-orange';
    else rTempBar.className = 'res-bar bg-green';
    
    const disk = stats.disk_percent || 0;
    rDiskVal.textContent = `${disk}%`;
    rDiskBar.style.width = `${disk}%`;

    // Alerts
    dAlerts.innerHTML = '';
    let hasAlerts = false;
    
    if (data.obstacle_status && data.obstacle_status.toLowerCase() !== 'clear') {
        dAlerts.innerHTML += `<div class="alert-item alert-danger"><i class="ph-fill ph-warning-octagon"></i> Obstacle: ${data.obstacle_status}</div>`;
        hasAlerts = true;
    }
    if (temp > 75) {
        dAlerts.innerHTML += `<div class="alert-item alert-warning"><i class="ph-fill ph-thermometer-hot"></i> High CPU Temperature</div>`;
        hasAlerts = true;
    }
    if (data.battery < 20 && data.battery > 0) {
        dAlerts.innerHTML += `<div class="alert-item alert-warning"><i class="ph-fill ph-battery-warning"></i> Low Battery</div>`;
        hasAlerts = true;
    }

    if (!hasAlerts) {
        dAlerts.innerHTML = `<div class="alert-ok"><i class="ph-fill ph-check-circle"></i> All systems nominal.</div>`;
    }
}

function updateTelemetry(data) {
    if (currentTab !== 'status') return;
    
    sSys.textContent = data.system || 'Online';
    sMov.textContent = data.running_status || '--';
    sDest.textContent = data.destination || '--';
    sTray.textContent = data.tray_status || '--';
    sObs.textContent = data.obstacle_status || '--';
    sRfid.textContent = data.rfid_status || '--';
    sUid.textContent = data.rfid_uid || '--';
    sLock.textContent = data.lock_status || '--';
    sSpk.textContent = data.speaker || '--';
    
    sRx.textContent = data.serial_rx || '--';
    sTx.textContent = data.serial_tx || '--';
}

/* ── DISPATCH ────────────────────────────────────────────────── */

async function dispatch(location) {
    showToast(`Dispatching to ${location.toUpperCase()}...`);
    try {
        const res = await fetch(`/api/go/${location}`, { method: 'GET' });
        const data = await res.json();
        if(data.success) {
            showToast('Command accepted.', 'success');
        } else {
            showToast(data.error || 'Dispatch failed.', 'error');
        }
    } catch (e) {
        showToast('Network error.', 'error');
    }
}

/* ── MANUAL CONTROL ──────────────────────────────────────────── */

const KEY_MAP = {
    'w': 'forward', 'ArrowUp': 'forward',
    's': 'backward', 'ArrowDown': 'backward',
    'a': 'left', 'ArrowLeft': 'left',
    'd': 'right', 'ArrowRight': 'right',
    'q': 'fl',
    'e': 'fr',
    'z': 'bl',
    'c': 'br',
    ' ': 'stop'
};

let manualEnabled = false;
let activeKeys = new Set();
let currentCmd = null;

function initManualControl() {
    manualToggle.addEventListener('change', (e) => {
        manualEnabled = e.target.checked;
        if (manualEnabled) {
            joyPad.classList.remove('disabled');
            mMode.textContent = 'Manual Override';
            mMode.className = 'c-red';
            sendManualCmd('mode_manual');
            showToast('Manual control enabled', 'warning');
        } else {
            joyPad.classList.add('disabled');
            mMode.textContent = 'Autonomous';
            mMode.className = '';
            sendManualCmd('mode_auto');
            showToast('Returned to autonomous mode');
        }
    });

    // Touch/Mouse events for UI buttons
    joyBtns.forEach(btn => {
        btn.addEventListener('mousedown', () => handleUIPress(btn));
        btn.addEventListener('touchstart', (e) => { e.preventDefault(); handleUIPress(btn); });
        
        btn.addEventListener('mouseup', () => handleUIRelease(btn));
        btn.addEventListener('mouseleave', () => handleUIRelease(btn));
        btn.addEventListener('touchend', (e) => { e.preventDefault(); handleUIRelease(btn); });
    });

    // Keyboard events
    window.addEventListener('keydown', (e) => {
        if (!manualEnabled || currentTab !== 'manual') return;
        if (e.repeat) return;
        
        const cmd = KEY_MAP[e.key.toLowerCase()] || KEY_MAP[e.key];
        if (cmd) {
            e.preventDefault();
            activeKeys.add(cmd);
            updateMovementFromKeys();
            highlightButton(cmd, true);
        }
    });

    window.addEventListener('keyup', (e) => {
        if (!manualEnabled || currentTab !== 'manual') return;
        
        const cmd = KEY_MAP[e.key.toLowerCase()] || KEY_MAP[e.key];
        if (cmd) {
            e.preventDefault();
            activeKeys.delete(cmd);
            updateMovementFromKeys();
            highlightButton(cmd, false);
        }
    });

    // Safety stop if window loses focus
    window.addEventListener('blur', () => {
        if (manualEnabled && currentCmd !== 'stop') {
            activeKeys.clear();
            joyBtns.forEach(b => b.classList.remove('pressed'));
            sendManualCmd('stop');
        }
    });
}

function handleUIPress(btn) {
    if (!manualEnabled) return;
    btn.classList.add('pressed');
    sendManualCmd(btn.getAttribute('data-cmd'));
}

function handleUIRelease(btn) {
    if (!manualEnabled) return;
    btn.classList.remove('pressed');
    if (activeKeys.size === 0) {
        sendManualCmd('stop');
    }
}

function highlightButton(cmd, active) {
    const btn = document.querySelector(`.jbtn[data-cmd="${cmd}"]`);
    if (btn) {
        if (active) btn.classList.add('pressed');
        else btn.classList.remove('pressed');
    }
}

function updateMovementFromKeys() {
    if (activeKeys.has('stop')) {
        sendManualCmd('stop');
        return;
    }
    
    // Diagonal combinations
    if (activeKeys.has('forward') && activeKeys.has('left')) return sendManualCmd('fl');
    if (activeKeys.has('forward') && activeKeys.has('right')) return sendManualCmd('fr');
    if (activeKeys.has('backward') && activeKeys.has('left')) return sendManualCmd('bl');
    if (activeKeys.has('backward') && activeKeys.has('right')) return sendManualCmd('br');
    
    // Single directions
    if (activeKeys.has('forward')) return sendManualCmd('forward');
    if (activeKeys.has('backward')) return sendManualCmd('backward');
    if (activeKeys.has('left')) return sendManualCmd('left');
    if (activeKeys.has('right')) return sendManualCmd('right');
    
    // No keys
    sendManualCmd('stop');
}

async function sendManualCmd(cmd) {
    if (cmd === currentCmd && !['stop', 'lock', 'unlock'].includes(cmd)) return; // Debounce repeats
    currentCmd = cmd;
    
    let displayCmd = cmd;
    if (cmd.startsWith('mode_')) displayCmd = cmd.replace('mode_', '');
    
    mCmd.textContent = displayCmd.toUpperCase();
    mTx.textContent = 'Transmitting...';
    mTx.className = 'c-orange';

    try {
        const res = await fetch('/api/manual_control', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: cmd })
        });
        
        if (res.ok) {
            mTx.textContent = 'Sent';
            mTx.className = 'c-green';
            setTimeout(() => { if (mTx.textContent === 'Sent') mTx.textContent = 'Ready'; }, 1000);
        } else {
            mTx.textContent = 'Error';
            mTx.className = 'c-red';
        }
    } catch (e) {
        mTx.textContent = 'Failed';
        mTx.className = 'c-red';
    }
}

/* ── DATA FETCHING ───────────────────────────────────────────── */

async function fetchHistory() {
    try {
        const res = await fetch('/api/history');
        if (!res.ok) return;
        const data = await res.json();
        
        const tbody = document.getElementById('hist-body');
        if (Array.isArray(data) && data.length > 0) {
            tbody.innerHTML = data.map(item => `
                <tr>
                    <td>${item.timestamp}</td>
                    <td>${item.event}</td>
                    <td>${item.destination}</td>
                    <td>${item.status}</td>
                </tr>
            `).join('');
        }
    } catch (e) {
        console.error('History fetch failed');
    }
}

async function fetchLogs() {
    try {
        const res = await fetch('/api/logs');
        if (!res.ok) return;
        const data = await res.json();
        
        const box = document.getElementById('log-box');
        if (Array.isArray(data) && data.length > 0) {
            box.innerHTML = data.map(log => {
                let lvlClass = 'log-INFO';
                if (log.level === 'WARNING') lvlClass = 'log-WARNING';
                if (log.level === 'ERROR') lvlClass = 'log-ERROR';
                
                return `<div class="log-line"><span class="log-time">[${log.timestamp}]</span> <span class="${lvlClass}">[${log.level}]</span> <span class="log-module">[${log.module}]</span> ${log.message}</div>`;
            }).join('');
            box.scrollTop = box.scrollHeight;
        }
    } catch (e) {
        console.error('Log fetch failed');
    }
}
