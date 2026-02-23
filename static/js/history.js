// ============================================
// PromoSpread History JavaScript
// ============================================

let currentMonth = new Date().getMonth();
let currentYear = new Date().getFullYear();
let eventDates = {};

// Load event dates
async function loadEventDates() {
    try {
        const resp = await fetch('/api/history-dates');
        const dates = await resp.json();
        eventDates = {};
        dates.forEach(d => {
            eventDates[d.date] = d.events;
        });
        renderCalendar();
    } catch(e) {
        console.error('Failed to load event dates:', e);
        renderCalendar();
    }
}

function renderCalendar() {
    const grid = document.getElementById('calendar-grid');
    const title = document.getElementById('calendar-title');
    
    const months = ['January', 'February', 'March', 'April', 'May', 'June',
                    'July', 'August', 'September', 'October', 'November', 'December'];
    
    title.textContent = `${months[currentMonth]} ${currentYear}`;
    
    // Clear previous days (keep headers)
    const headers = grid.querySelectorAll('.cal-header');
    grid.innerHTML = '';
    headers.forEach(h => grid.appendChild(h));
    
    // Re-add headers if needed
    if (grid.children.length === 0) {
        ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].forEach(day => {
            const h = document.createElement('div');
            h.className = 'cal-header';
            h.textContent = day;
            grid.appendChild(h);
        });
    }
    
    const firstDay = new Date(currentYear, currentMonth, 1).getDay();
    const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();
    const today = new Date();
    
    // Previous month days
    const prevMonthDays = new Date(currentYear, currentMonth, 0).getDate();
    for (let i = firstDay - 1; i >= 0; i--) {
        const day = document.createElement('div');
        day.className = 'cal-day other-month';
        day.textContent = prevMonthDays - i;
        grid.appendChild(day);
    }
    
    // Current month days
    for (let d = 1; d <= daysInMonth; d++) {
        const day = document.createElement('div');
        day.className = 'cal-day';
        day.textContent = d;
        
        const dateStr = `${currentYear}-${String(currentMonth + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
        
        if (today.getDate() === d && today.getMonth() === currentMonth && today.getFullYear() === currentYear) {
            day.classList.add('today');
        }
        
        if (eventDates[dateStr]) {
            day.classList.add('has-events');
            day.title = `${eventDates[dateStr]} events`;
        }
        
        day.addEventListener('click', () => {
            document.querySelectorAll('.cal-day.selected').forEach(el => el.classList.remove('selected'));
            day.classList.add('selected');
            loadDateHistory(dateStr);
        });
        
        grid.appendChild(day);
    }
    
    // Next month days
    const totalCells = grid.children.length - 7; // subtract headers
    const remaining = 42 - totalCells; // 6 rows x 7 days
    for (let i = 1; i <= remaining; i++) {
        const day = document.createElement('div');
        day.className = 'cal-day other-month';
        day.textContent = i;
        grid.appendChild(day);
    }
}

function prevMonth() {
    currentMonth--;
    if (currentMonth < 0) {
        currentMonth = 11;
        currentYear--;
    }
    renderCalendar();
}

function nextMonth() {
    currentMonth++;
    if (currentMonth > 11) {
        currentMonth = 0;
        currentYear++;
    }
    renderCalendar();
}

async function loadDateHistory(dateStr) {
    const titleEl = document.getElementById('selected-date-title');
    const feedEl = document.getElementById('day-activity-feed');
    
    titleEl.textContent = `Activity for ${dateStr}`;
    feedEl.innerHTML = '<p style="text-align:center;color:#718096;">Loading...</p>';
    
    try {
        const resp = await fetch(`/api/history/${dateStr}`);
        const activities = await resp.json();
        
        if (activities.length === 0) {
            feedEl.innerHTML = `
                <div class="feed-placeholder" style="padding:30px;">
                    <i class="fas fa-calendar-times fa-2x"></i>
                    <p>No activity recorded for ${dateStr}</p>
                </div>
            `;
            return;
        }
        
        const icons = {
            'post_created': 'fa-paper-plane',
            'email_sent': 'fa-envelope',
            'link_added': 'fa-plus-circle'
        };
        
        feedEl.innerHTML = activities.map(a => `
            <div class="activity-item ${a.action}">
                <div class="activity-icon">
                    <i class="fas ${icons[a.action] || 'fa-info-circle'}"></i>
                </div>
                <div class="activity-content">
                    <p>${a.details}</p>
                    <span class="activity-time">${new Date(a.timestamp).toLocaleString()}</span>
                    ${a.platform ? `<span class="activity-platform">${a.platform}</span>` : ''}
                    ${a.region ? `<span class="activity-region">${a.region}</span>` : ''}
                </div>
            </div>
        `).join('');
        
    } catch(e) {
        feedEl.innerHTML = `<p style="color:var(--danger);">Failed to load: ${e.message}</p>`;
    }
}

// Initialize
loadEventDates();