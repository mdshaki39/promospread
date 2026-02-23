// ============================================
// PromoSpread Live Feed JavaScript
// ============================================

const socket = io();
let feedItems = 0;
let currentFilter = 'all';
let platformCounts = {};

socket.on('connect', () => {
    document.getElementById('live-text').textContent = 'Connected — Live';
});

socket.on('disconnect', () => {
    document.getElementById('live-text').textContent = 'Disconnected';
});

// ---- Stats Updates ----
socket.on('initial_stats', updateLiveStats);
socket.on('stats_update', updateLiveStats);

function updateLiveStats(data) {
    updateEl('live-posts', data.total_posts);
    updateEl('live-emails', data.total_emails_sent);
    updateEl('live-clicks', data.total_clicks);
    updateEl('live-sales', data.total_sales);
    updateEl('live-emails-db', data.emails_in_db);
    
    if (data.scheduler) {
        updateEl('live-threads', data.active_threads || 0);
    }
    
    if (data.platform_stats) {
        updatePlatformStats(data.platform_stats, data.total_posts);
    }
}

function updateEl(id, val) {
    const el = document.getElementById(id);
    if (el && el.textContent !== String(val)) {
        el.textContent = val;
        el.style.transition = 'transform 0.2s';
        el.style.transform = 'scale(1.2)';
        setTimeout(() => el.style.transform = 'scale(1)', 200);
    }
}

// ---- New Post ----
socket.on('new_post', (data) => {
    addFeedItem('post', 
        `📤 <strong>${data.platform}</strong> — ${data.type} post to ${data.country}, ${data.region}`,
        `${data.caption || ''}`,
        data.timestamp,
        { platform: data.platform, region: data.region, type: data.type }
    );
    
    platformCounts[data.platform] = (platformCounts[data.platform] || 0) + 1;
    
    const postsEl = document.getElementById('live-posts');
    if (postsEl) postsEl.textContent = parseInt(postsEl.textContent) + 1;
});

// ---- Email Sent ----
socket.on('email_sent', (data) => {
    addFeedItem('email',
        `📧 Email sent to <strong>${data.to}</strong>`,
        `Subject: ${data.subject}`,
        data.timestamp,
        { region: data.region }
    );
    
    const emailsEl = document.getElementById('live-emails');
    if (emailsEl) emailsEl.textContent = parseInt(emailsEl.textContent) + 1;
});

// ---- Emails Collected ----
socket.on('emails_collected', (data) => {
    addFeedItem('info',
        `📋 Collected <strong>${data.count}</strong> emails from <strong>${data.region}</strong>`,
        `Total in database: ${data.total_in_db}`,
        new Date().toISOString(),
        { region: data.region }
    );
    
    updateEl('live-emails-db', data.total_in_db);
});

// ---- Errors ----
socket.on('error', (data) => {
    addFeedItem('error',
        `⚠️ Error: ${data.message}`,
        '',
        new Date().toISOString(),
        {}
    );
});

// ---- Feed Functions ----
function addFeedItem(type, title, detail, timestamp, meta) {
    const feed = document.getElementById('live-feed');
    
    // Remove placeholder if exists
    const placeholder = feed.querySelector('.feed-placeholder');
    if (placeholder) placeholder.remove();
    
    const icons = {
        'post': 'fa-paper-plane',
        'email': 'fa-envelope',
        'click': 'fa-mouse-pointer',
        'sale': 'fa-shopping-cart',
        'error': 'fa-exclamation-triangle',
        'info': 'fa-info-circle'
    };
    
    const item = document.createElement('div');
    item.className = `feed-item ${type}`;
    item.setAttribute('data-type', type);
    
    if (currentFilter !== 'all' && currentFilter !== type) {
        item.style.display = 'none';
    }
    
    const time = timestamp ? new Date(timestamp).toLocaleTimeString() : new Date().toLocaleTimeString();
    
    item.innerHTML = `
        <div class="feed-icon">
            <i class="fas ${icons[type] || 'fa-circle'}"></i>
        </div>
        <div class="feed-content">
            <p>${title}</p>
            ${detail ? `<p style="font-size:12px; color:#718096; margin-top:4px;">${detail.substring(0, 100)}</p>` : ''}
            <div class="feed-meta">
                <span class="feed-time">${time}</span>
                ${meta.platform ? `<span class="activity-platform">${meta.platform}</span>` : ''}
                ${meta.region ? `<span class="activity-region">${meta.region}</span>` : ''}
                ${meta.type ? `<span style="background:rgba(79,172,254,0.1);color:#4facfe;font-size:11px;padding:2px 8px;border-radius:10px;">${meta.type}</span>` : ''}
            </div>
        </div>
    `;
    
    feed.insertBefore(item, feed.firstChild);
    feedItems++;
    
    // Keep max 200 items
    while (feed.children.length > 200) {
        feed.removeChild(feed.lastChild);
    }
}

function filterFeed(type) {
    currentFilter = type;
    
    // Update tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.textContent.toLowerCase().includes(type) || (type === 'all' && btn.textContent === 'All')) {
            btn.classList.add('active');
        }
    });
    
    // Filter items
    document.querySelectorAll('.feed-item').forEach(item => {
        if (type === 'all' || item.getAttribute('data-type') === type) {
            item.style.display = 'flex';
        } else {
            item.style.display = 'none';
        }
    });
}

function updatePlatformStats(stats, total) {
    const container = document.getElementById('live-platform-stats');
    if (!container) return;
    
    container.innerHTML = stats.map(item => {
        const pct = total > 0 ? (item.count / total * 100) : 0;
        return `
            <div class="bar-item">
                <span class="bar-label">${item.platform}</span>
                <div class="bar-track">
                    <div class="bar-fill" style="width: ${pct}%;"></div>
                </div>
                <span class="bar-value">${item.count}</span>
            </div>
        `;
    }).join('');
}

// Request stats periodically
setInterval(() => {
    socket.emit('request_stats');
}, 3000);