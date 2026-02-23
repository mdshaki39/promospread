// ============================================
// PromoSpread Dashboard JavaScript
// ============================================

const socket = io();
let schedulerRunning = false;

// ---- Socket Connection ----
socket.on('connect', () => {
    document.getElementById('live-text').textContent = 'Connected';
    document.getElementById('live-dot').style.background = 'rgba(67, 233, 123, 0.1)';
    console.log('Connected to PromoSpread server');
});

socket.on('disconnect', () => {
    document.getElementById('live-text').textContent = 'Disconnected';
    document.getElementById('live-dot').style.background = 'rgba(245, 87, 108, 0.1)';
});

// ---- Initial Stats ----
socket.on('initial_stats', (data) => {
    updateStats(data);
    if (data.scheduler && data.scheduler.is_running) {
        setSchedulerUI(true);
    }
});

// ---- Live Updates ----
socket.on('stats_update', (data) => {
    updateStats(data);
});

socket.on('new_post', (data) => {
    addActivityItem('post_created', 
        `📤 Posted to <strong>${data.platform}</strong> targeting ${data.country}, ${data.region}`,
        data.timestamp, data.platform, data.region
    );
    incrementStat('stat-total-posts');
    incrementStat('stat-today-posts');
    showToast(`Post created on ${data.platform}`, 'success');
});

socket.on('email_sent', (data) => {
    addActivityItem('email_sent',
        `📧 Email sent to <strong>${data.to}</strong> | ${data.subject.substring(0, 40)}...`,
        data.timestamp, 'email', data.region
    );
    incrementStat('stat-total-emails');
    incrementStat('stat-today-emails');
});

socket.on('emails_collected', (data) => {
    updateElement('stat-emails-db', data.total_in_db);
    showToast(`Collected ${data.count} emails from ${data.region}`, 'info');
});

socket.on('scheduler_started', () => {
    setSchedulerUI(true);
    showToast('Scheduler started! 🚀', 'success');
});

socket.on('scheduler_stopped', () => {
    setSchedulerUI(false);
    showToast('Scheduler stopped', 'info');
});

socket.on('error', (data) => {
    console.error('Error:', data);
    showToast(`Error: ${data.message}`, 'error');
});

// ---- Functions ----
function updateStats(data) {
    updateElement('stat-active-links', data.active_links);
    updateElement('stat-total-posts', data.total_posts);
    updateElement('stat-total-emails', data.total_emails_sent);
    updateElement('stat-total-clicks', data.total_clicks);
    updateElement('stat-total-sales', data.total_sales);
    updateElement('stat-revenue', '$' + (data.total_revenue || 0).toFixed(2));
    updateElement('stat-today-posts', data.today_posts);
    updateElement('stat-today-emails', data.today_emails);
    updateElement('stat-today-clicks', data.today_clicks);
    updateElement('stat-today-sales', data.today_sales);
    updateElement('stat-emails-db', data.emails_in_db);
    
    // Update platform chart
    if (data.platform_stats) {
        updateBarChart('platform-chart', data.platform_stats, data.total_posts);
    }
    
    // Update region chart
    if (data.region_stats) {
        updateBarChart('region-chart', data.region_stats, data.total_posts, true);
    }
}

function updateElement(id, value) {
    const el = document.getElementById(id);
    if (el) {
        if (el.textContent !== String(value)) {
            el.textContent = value;
            el.style.transform = 'scale(1.1)';
            setTimeout(() => el.style.transform = 'scale(1)', 200);
        }
    }
}

function incrementStat(id) {
    const el = document.getElementById(id);
    if (el) {
        const current = parseInt(el.textContent.replace(/[^0-9]/g, '')) || 0;
        el.textContent = current + 1;
        el.style.transform = 'scale(1.15)';
        el.style.color = '#43e97b';
        setTimeout(() => {
            el.style.transform = 'scale(1)';
            el.style.color = '';
        }, 300);
    }
}

function updateBarChart(containerId, data, total, isRegion = false) {
    const container = document.getElementById(containerId);
    if (!container || !data.length) return;
    
    container.innerHTML = data.map(item => {
        const key = item.platform || item.region;
        const pct = total > 0 ? (item.count / total * 100) : 0;
        const gradient = isRegion ? 
            'background: linear-gradient(90deg, #43e97b, #38f9d7);' : 
            'background: linear-gradient(90deg, #667eea, #764ba2);';
        
        return `
            <div class="bar-item">
                <span class="bar-label">${key}</span>
                <div class="bar-track">
                    <div class="bar-fill" style="width: ${pct}%; ${gradient}"></div>
                </div>
                <span class="bar-value">${item.count}</span>
            </div>
        `;
    }).join('');
}

function addActivityItem(action, details, timestamp, platform, region) {
    const feed = document.getElementById('activity-feed');
    if (!feed) return;
    
    const icons = {
        'post_created': 'fa-paper-plane',
        'email_sent': 'fa-envelope',
        'link_added': 'fa-plus-circle'
    };
    
    const item = document.createElement('div');
    item.className = `activity-item ${action}`;
    item.innerHTML = `
        <div class="activity-icon">
            <i class="fas ${icons[action] || 'fa-info-circle'}"></i>
        </div>
        <div class="activity-content">
            <p>${details}</p>
            <span class="activity-time">${new Date(timestamp).toLocaleString()}</span>
            ${platform ? `<span class="activity-platform">${platform}</span>` : ''}
            ${region ? `<span class="activity-region">${region}</span>` : ''}
        </div>
    `;
    
    feed.insertBefore(item, feed.firstChild);
    
    // Keep max 50 items
    while (feed.children.length > 50) {
        feed.removeChild(feed.lastChild);
    }
}

// ---- Scheduler Controls ----
function startScheduler() {
    fetch('/api/start', { method: 'POST' })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                setSchedulerUI(true);
            }
        });
}

function stopScheduler() {
    fetch('/api/stop', { method: 'POST' })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                setSchedulerUI(false);
            }
        });
}

function setSchedulerUI(running) {
    schedulerRunning = running;
    const status = document.getElementById('scheduler-status');
    const startBtn = document.getElementById('btn-start');
    const stopBtn = document.getElementById('btn-stop');
    
    if (running) {
        status.textContent = 'Running';
        status.className = 'status-badge status-running';
        startBtn.style.display = 'none';
        stopBtn.style.display = 'inline-flex';
    } else {
        status.textContent = 'Stopped';
        status.className = 'status-badge status-stopped';
        startBtn.style.display = 'inline-flex';
        stopBtn.style.display = 'none';
    }
}

// ---- Link Actions ----
function pauseLink(id) {
    fetch(`/api/link/${id}/pause`, { method: 'POST' })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                showToast('Link paused', 'info');
                location.reload();
            }
        });
}

function resumeLink(id) {
    fetch(`/api/link/${id}/resume`, { method: 'POST' })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                showToast('Link resumed', 'success');
                location.reload();
            }
        });
}

function deleteLink(id) {
    if (confirm('Are you sure you want to delete this link?')) {
        fetch(`/api/link/${id}/delete`, { method: 'POST' })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    showToast('Link deleted', 'info');
                    document.getElementById(`link-row-${id}`).remove();
                }
            });
    }
}

function viewLink(id) {
    fetch(`/api/links/${id}`)
        .then(r => r.json())
        .then(data => {
            const modal = document.getElementById('link-modal');
            const body = document.getElementById('modal-body');
            
            const link = data.link;
            const posts = data.posts;
            const emails = data.emails;
            
            body.innerHTML = `
                <div class="stat-card" style="margin-bottom:20px;">
                    <div class="stat-info" style="width:100%;">
                        <h3 style="font-size:18px; word-break:break-all;">${link.url}</h3>
                        <p>${link.title || 'No title'} — ${link.description || 'No description'}</p>
                    </div>
                </div>
                
                <div class="stats-grid small" style="margin-bottom:20px;">
                    <div class="stat-card mini">
                        <span class="mini-value">${link.total_posts}</span>
                        <span class="mini-label">Posts</span>
                    </div>
                    <div class="stat-card mini">
                        <span class="mini-value">${link.total_emails_sent}</span>
                        <span class="mini-label">Emails</span>
                    </div>
                    <div class="stat-card mini">
                        <span class="mini-value">${link.total_clicks}</span>
                        <span class="mini-label">Clicks</span>
                    </div>
                    <div class="stat-card mini">
                        <span class="mini-value">${link.total_sales}</span>
                        <span class="mini-label">Sales</span>
                    </div>
                </div>
                
                <h3 style="margin-bottom:12px;">Recent Posts</h3>
                <div style="max-height:200px; overflow-y:auto; margin-bottom:20px;">
                    ${posts.map(p => `
                        <div class="feed-item post" style="border-left:3px solid var(--info); padding:8px 12px; margin-bottom:4px;">
                            <div class="feed-content">
                                <p><strong>${p.platform}</strong> — ${p.region}, ${p.country}</p>
                                <p style="font-size:12px; color:#718096;">${p.created_at}</p>
                            </div>
                        </div>
                    `).join('') || '<p style="color:#718096;">No posts yet</p>'}
                </div>
                
                <h3 style="margin-bottom:12px;">Recent Emails</h3>
                <div style="max-height:200px; overflow-y:auto;">
                    ${emails.map(e => `
                        <div class="feed-item email" style="border-left:3px solid #f093fb; padding:8px 12px; margin-bottom:4px;">
                            <div class="feed-content">
                                <p><strong>${e.email_address}</strong></p>
                                <p style="font-size:12px;">${e.subject}</p>
                                <p style="font-size:11px; color:#718096;">
                                    ${e.sent_at} | 
                                    Opened: ${e.opened ? '✅' : '❌'} | 
                                    Clicked: ${e.clicked ? '✅' : '❌'} |
                                    Sale: ${e.sale_made ? '💰' : '—'}
                                </p>
                            </div>
                        </div>
                    `).join('') || '<p style="color:#718096;">No emails yet</p>'}
                </div>
            `;
            
            modal.style.display = 'flex';
        });
}

function closeModal() {
    document.getElementById('link-modal').style.display = 'none';
}

// Close modal on outside click
document.getElementById('link-modal')?.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) closeModal();
});

// ---- Toast Notification ----
function showToast(message, type = 'info') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ---- Auto-refresh Stats ----
setInterval(() => {
    if (schedulerRunning) {
        socket.emit('request_stats');
    }
}, 5000);

// ---- Check scheduler status on load ----
fetch('/api/scheduler-status')
    .then(r => r.json())
    .then(data => {
        if (data.is_running) {
            setSchedulerUI(true);
        }
    });