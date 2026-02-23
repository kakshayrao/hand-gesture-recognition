/**
 * Hand Gesture Recognition - Frontend App
 * Polls /status and shows matching monkey image side-by-side.
 */

// Gesture display metadata
const GESTURE_MAP = {
    peace: { emoji: '✌️', name: 'Peace Sign' },
    thumbs_up: { emoji: '👍', name: 'Thumbs Up' },
    open_palm: { emoji: '🖐️', name: 'Open Palm' },
    hang_loose: { emoji: '🤙', name: 'Hang Loose' },
    pointing_up: { emoji: '☝️', name: 'Point Up' },
    fist: { emoji: '✊', name: 'Fist' },
    monkey_pose: { emoji: '🐵', name: 'Monkey Pose!' },
    hands_up: { emoji: '🎉', name: 'Hands Up!' },
};

// DOM elements
const statusBadge = document.getElementById('statusBadge');
const statusText = document.getElementById('statusText');
const fpsBadge = document.getElementById('fpsBadge');
const gestureTag = document.getElementById('gestureTag');
const gestureEmoji = document.getElementById('gestureEmoji');
const gestureName = document.getElementById('gestureName');
const monkeyWaiting = document.getElementById('monkeyWaiting');
const monkeyImage = document.getElementById('monkeyImage');
const monkeyPanel = document.querySelector('.monkey-panel');
const videoFeed = document.getElementById('videoFeed');
const videoPlaceholder = document.getElementById('videoPlaceholder');
const btnStart = document.getElementById('btnStart');
const btnStop = document.getElementById('btnStop');
const btnClose = document.getElementById('btnClose');
const gestureCards = document.querySelectorAll('.gesture-card');

let lastGesture = null;
let isRunning = true;
let pollInterval = null;

/**
 * Create floating particles for background.
 */
function createParticles() {
    const container = document.getElementById('particles');
    const colors = [
        'rgba(102, 126, 234, 0.4)',
        'rgba(118, 75, 162, 0.4)',
        'rgba(0, 230, 118, 0.3)',
        'rgba(179, 136, 255, 0.4)',
    ];

    for (let i = 0; i < 25; i++) {
        const p = document.createElement('div');
        p.className = 'particle';
        p.style.left = `${Math.random() * 100}%`;
        p.style.animationDelay = `${Math.random() * 8}s`;
        p.style.animationDuration = `${6 + Math.random() * 6}s`;
        p.style.background = colors[Math.floor(Math.random() * colors.length)];
        const size = `${2 + Math.random() * 3}px`;
        p.style.width = size;
        p.style.height = size;
        container.appendChild(p);
    }
}

/**
 * Update UI with gesture state.
 */
function updateUI(data) {
    const { gesture, confidence, monkey_image, fps } = data;

    // FPS
    if (fps !== undefined) {
        fpsBadge.textContent = `${fps} FPS`;
    }

    // Status badge
    if (gesture) {
        const g = GESTURE_MAP[gesture];
        statusBadge.className = 'status-badge detecting';
        statusText.textContent = g ? g.name : gesture;

        if (['monkey_pose', 'hands_up'].includes(gesture)) {
            statusBadge.className = 'status-badge monkey-active';
        }
    } else {
        statusBadge.className = 'status-badge';
        statusText.textContent = 'Show a gesture';
    }

    // Gesture tag
    if (gesture && GESTURE_MAP[gesture]) {
        const g = GESTURE_MAP[gesture];
        gestureEmoji.textContent = g.emoji;
        gestureName.textContent = g.name;
        gestureTag.classList.add('detected');
    } else {
        gestureEmoji.textContent = '👋';
        gestureName.textContent = 'Waiting...';
        gestureTag.classList.remove('detected');
    }

    // Monkey image
    if (monkey_image) {
        if (gesture !== lastGesture) {
            monkeyImage.src = monkey_image;
            monkeyImage.style.display = 'block';
            monkeyWaiting.style.display = 'none';
            monkeyPanel.classList.add('active');

            // Re-trigger animation
            monkeyImage.style.animation = 'none';
            monkeyImage.offsetHeight; // reflow
            monkeyImage.style.animation = '';
        }
    } else {
        monkeyImage.style.display = 'none';
        monkeyWaiting.style.display = 'flex';
        monkeyPanel.classList.remove('active');
    }

    // Highlight active gesture card
    gestureCards.forEach(card => {
        card.classList.toggle('active', card.dataset.gesture === gesture);
    });

    lastGesture = gesture;
}

/**
 * Poll the status endpoint.
 */
async function pollStatus() {
    if (!isRunning) return;
    try {
        const res = await fetch('/status');
        if (res.ok) {
            const data = await res.json();
            updateUI(data);
        }
    } catch (e) {
        // Server may not be ready
    }
}

/**
 * Camera controls.
 */
btnStop.addEventListener('click', async () => {
    await fetch('/control/stop');
    isRunning = false;
    videoFeed.style.display = 'none';
    videoPlaceholder.style.display = 'flex';
    btnStop.style.display = 'none';
    btnStart.style.display = 'flex';
});

btnStart.addEventListener('click', async () => {
    await fetch('/control/start');
    isRunning = true;
    // Restart the video feed by re-setting the src
    videoFeed.src = '/video_feed?' + Date.now();
    videoFeed.style.display = 'block';
    videoPlaceholder.style.display = 'none';
    btnStart.style.display = 'none';
    btnStop.style.display = 'flex';
});

btnClose.addEventListener('click', async () => {
    await fetch('/control/stop');
    isRunning = false;
    clearInterval(pollInterval);
    document.body.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:center;height:100vh;flex-direction:column;gap:16px;font-family:'Outfit',sans-serif;">
            <div style="font-size:64px;">🐵</div>
            <h2 style="color:#f0f0f5;font-size:24px;">Session Ended</h2>
            <p style="color:#8888aa;font-size:14px;">You can close this tab or refresh to restart.</p>
            <button onclick="location.reload()" style="margin-top:12px;padding:10px 28px;border-radius:100px;border:1px solid rgba(255,255,255,0.15);background:rgba(20,20,35,0.7);color:#b388ff;font-family:'Outfit',sans-serif;font-size:14px;font-weight:600;cursor:pointer;">
                Restart
            </button>
        </div>
    `;
});

// Initialize
createParticles();
pollInterval = setInterval(pollStatus, 250);
