const POLL_INTERVAL = 15000; // 15 seconds
const API_URL = '/api/events';

const eventsContainer = document.getElementById('events-container');
const statusDot = document.querySelector('.status-dot');
const statusText = document.getElementById('status-text');
const lastUpdate = document.getElementById('last-update');

let isFirstLoad = true;
let previousEventIds = new Set();


function formatTimestamp(isoString) {
    const date = new Date(isoString);

    // Get day with ordinal suffix
    const day = date.getUTCDate();
    const ordinal = getOrdinalSuffix(day);

    // Get month name
    const months = ['January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'];
    const month = months[date.getUTCMonth()];

    const year = date.getUTCFullYear();

    // Get time in 12-hour format
    let hours = date.getUTCHours();
    const minutes = date.getUTCMinutes().toString().padStart(2, '0');
    const ampm = hours >= 12 ? 'PM' : 'AM';
    hours = hours % 12 || 12;

    return `${day}${ordinal} ${month} ${year} - ${hours}:${minutes} ${ampm} UTC`;
}

/**
 * Get ordinal suffix for a number (1st, 2nd, 3rd, 4th, etc.)
 */
function getOrdinalSuffix(n) {
    const s = ['th', 'st', 'nd', 'rd'];
    const v = n % 100;
    return s[(v - 20) % 10] || s[v] || s[0];
}

/**
 * Format event message based on action type
 */
function formatEventMessage(event) {
    const author = `<span class="author-name">"${event.author}"</span>`;
    const fromBranch = `<span class="branch">${event.from_branch}</span>`;
    const toBranch = `<span class="branch">${event.to_branch}</span>`;

    switch (event.action) {
        case 'PUSH':
            return `${author} pushed to ${toBranch}`;
        case 'PULL_REQUEST':
            return `${author} submitted a pull request from ${fromBranch} to ${toBranch}`;
        case 'MERGE':
            return `${author} merged branch ${fromBranch} to ${toBranch}`;
        default:
            return `${author} performed ${event.action}`;
    }
}

/**
 * Create HTML for an event card
 */
function createEventCard(event, isNew = false) {
    const card = document.createElement('div');
    card.className = `event-card ${isNew ? 'new' : ''}`;
    card.dataset.requestId = event.request_id;

    card.innerHTML = `
        <div class="event-header">
            <span class="event-badge ${event.action.toLowerCase()}">${event.action}</span>
        </div>
        <p class="event-message">${formatEventMessage(event)} on ${formatTimestamp(event.timestamp)}</p>
    `;

    return card;
}

/**
 * Render events to the container
 */
function renderEvents(events) {
    if (events.length === 0) {
        eventsContainer.innerHTML = `
            <div class="empty-state">
                <div class="icon">📭</div>
                <p>No events yet. Push some code or create a pull request!</p>
            </div>
        `;
        return;
    }

    // Check for new events
    const currentIds = new Set(events.map(e => e.request_id + e.action));

    if (isFirstLoad) {
        // First load - render all events
        eventsContainer.innerHTML = '';
        events.forEach(event => {
            eventsContainer.appendChild(createEventCard(event, false));
        });
        previousEventIds = currentIds;
        isFirstLoad = false;
    } else {
        // Subsequent loads - highlight new events
        eventsContainer.innerHTML = '';
        events.forEach(event => {
            const eventKey = event.request_id + event.action;
            const isNew = !previousEventIds.has(eventKey);
            eventsContainer.appendChild(createEventCard(event, isNew));
        });
        previousEventIds = currentIds;
    }
}

/**
 * Update connection status
 */
function updateStatus(connected, message) {
    statusText.textContent = message;
    if (connected) {
        statusDot.classList.add('connected');
    } else {
        statusDot.classList.remove('connected');
    }
}

/**
 * Update last update timestamp
 */
function updateLastUpdate() {
    const now = new Date();
    lastUpdate.textContent = now.toLocaleTimeString();
}

/**
 * Fetch events from the API
 */
async function fetchEvents() {
    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const events = await response.json();
        renderEvents(events);
        updateStatus(true, 'Connected');
        updateLastUpdate();

    } catch (error) {
        console.error('Error fetching events:', error);
        updateStatus(false, 'Connection error');

        if (isFirstLoad) {
            eventsContainer.innerHTML = `
                <div class="empty-state">
                    <div class="icon">⚠️</div>
                    <p>Failed to load events. Please check your connection.</p>
                </div>
            `;
        }
    }
}

fetchEvents();

// Poll every 15 seconds
setInterval(fetchEvents, POLL_INTERVAL);

console.log(`📡 Polling for events every ${POLL_INTERVAL / 1000} seconds...`);
