// Global variables
let currentFlashcards = [];
let currentCardIndex = 0;
let isCardFlipped = false;
let currentUser = null;
let accessToken = localStorage.getItem('accessToken');
let refreshToken = localStorage.getItem('refreshToken');

// DOM elements
const navTabs = document.querySelectorAll('.nav-tab');
const contentSections = document.querySelectorAll('.content-section');
const studyNotesInput = document.getElementById('studyNotes');
const generateBtn = document.getElementById('generateBtn');
const flashcardsDisplay = document.getElementById('flashcardsDisplay');
const loadingModal = document.getElementById('loadingModal');

// Auth elements
const authModal = document.getElementById('authModal');
const loginBtn = document.getElementById('loginBtn');
const registerBtn = document.getElementById('registerBtn');
const logoutBtn = document.getElementById('logoutBtn');
const closeAuthModal = document.getElementById('closeAuthModal');
const authTabs = document.querySelectorAll('.auth-tab');
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');
const loginFormElement = document.getElementById('loginFormElement');
const registerFormElement = document.getElementById('registerFormElement');
const userInfo = document.getElementById('userInfo');
const authButtons = document.getElementById('authButtons');
const username = document.getElementById('username');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeNavigation();
    initializeEventListeners();
    initializeAuth();
    loadSubscriptionPlans();
    loadAnalyticsData();
});

// Authentication system
function initializeAuth() {
    // Check if user is already logged in
    if (accessToken) {
        verifyTokenAndLoadUser();
    } else {
        showAuthButtons();
    }
}

async function verifyTokenAndLoadUser() {
    try {
        const response = await fetch('/api/auth/me', {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            currentUser = data.data.user;
            showUserInfo();
            enableAuthenticatedFeatures();
        } else {
            // Token is invalid, try to refresh
            await refreshAccessToken();
        }
    } catch (error) {
        console.error('Error verifying token:', error);
        logout();
    }
}

async function refreshAccessToken() {
    if (!refreshToken) {
        logout();
        return;
    }
    
    try {
        const response = await fetch('/api/auth/refresh', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ refresh_token: refreshToken })
        });
        
        if (response.ok) {
            const data = await response.json();
            accessToken = data.data.access_token;
            localStorage.setItem('accessToken', accessToken);
            await verifyTokenAndLoadUser();
        } else {
            logout();
        }
    } catch (error) {
        console.error('Error refreshing token:', error);
        logout();
    }
}

function showUserInfo() {
    if (currentUser) {
        username.textContent = currentUser.username;
        userInfo.style.display = 'flex';
        authButtons.style.display = 'none';
    }
}

function showAuthButtons() {
    userInfo.style.display = 'none';
    authButtons.style.display = 'flex';
}

function logout() {
    currentUser = null;
    accessToken = null;
    refreshToken = null;
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    showAuthButtons();
    disableAuthenticatedFeatures();
    showNotification('Logged out successfully', 'success');
}

function enableAuthenticatedFeatures() {
    // Enable features that require authentication
    generateBtn.disabled = false;
    generateBtn.style.opacity = '1';
}

function disableAuthenticatedFeatures() {
    // Disable features that require authentication
    generateBtn.disabled = true;
    generateBtn.style.opacity = '0.6';
}

// Auth modal management
function openAuthModal(tab = 'login') {
    authModal.style.display = 'flex';
    switchAuthTab(tab);
}

function closeAuthModalFunc() {
    authModal.style.display = 'none';
}

function switchAuthTab(tab) {
    authTabs.forEach(t => t.classList.remove('active'));
    loginForm.classList.remove('active');
    registerForm.classList.remove('active');
    
    if (tab === 'login') {
        document.querySelector('[data-tab="login"]').classList.add('active');
        loginForm.classList.add('active');
    } else {
        document.querySelector('[data-tab="register"]').classList.add('active');
        registerForm.classList.add('active');
    }
}

// Navigation system
function initializeNavigation() {
    navTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetTab = tab.getAttribute('data-tab');
            switchTab(targetTab);
        });
    });
}

function switchTab(targetTab) {
    // Update navigation tabs
    navTabs.forEach(tab => {
        tab.classList.remove('active');
        if (tab.getAttribute('data-tab') === targetTab) {
            tab.classList.add('active');
        }
    });

    // Update content sections
    contentSections.forEach(section => {
        section.classList.remove('active');
        if (section.id === `${targetTab}Section`) {
            section.classList.add('active');
        }
    });

    // Load specific data for each tab
    switch (targetTab) {
        case 'flashcards':
            // Already loaded
            break;
        case 'premium':
            loadSubscriptionPlans();
            break;
        case 'analytics':
            loadAnalyticsData();
            break;
        case 'community':
            loadCommunityData();
            break;
    }
}

// Event listeners
function initializeEventListeners() {
    // Auth event listeners
    loginBtn.addEventListener('click', () => openAuthModal('login'));
    registerBtn.addEventListener('click', () => openAuthModal('register'));
    logoutBtn.addEventListener('click', logout);
    closeAuthModal.addEventListener('click', closeAuthModalFunc);
    
    // Close modal when clicking outside
    authModal.addEventListener('click', (e) => {
        if (e.target === authModal) {
            closeAuthModalFunc();
        }
    });
    
    // Auth tab switching
    authTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetTab = tab.getAttribute('data-tab');
            switchAuthTab(targetTab);
        });
    });
    
    // Form submissions
    loginFormElement.addEventListener('submit', handleLogin);
    registerFormElement.addEventListener('submit', handleRegister);
    
    // Generate flashcards button
    if (generateBtn) {
        generateBtn.addEventListener('click', generateFlashcards);
    }

    // Study notes input
    if (studyNotesInput) {
        studyNotesInput.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                generateFlashcards();
            }
        });
    }

    // Plan buttons
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('plan-btn')) {
            handlePlanSelection(e.target);
        }
    });

    // Form submissions
    document.addEventListener('submit', (e) => {
        if (e.target.classList.contains('participant-form')) {
            e.preventDefault();
            handleParticipantRegistration(e.target);
        }
        if (e.target.classList.contains('assessment-form')) {
            e.preventDefault();
            handleAssessmentRecording(e.target);
        }
    });
}

// Auth form handlers
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    if (!email || !password) {
        showNotification('Please fill in all fields', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            accessToken = data.data.access_token;
            refreshToken = data.data.refresh_token;
            localStorage.setItem('accessToken', accessToken);
            localStorage.setItem('refreshToken', refreshToken);
            
            currentUser = data.data.user;
            showUserInfo();
            enableAuthenticatedFeatures();
            closeAuthModalFunc();
            showNotification('Login successful!', 'success');
            
            // Clear form
            loginFormElement.reset();
        } else {
            showNotification(data.error || 'Login failed', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showNotification('Login failed. Please try again.', 'error');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('registerUsername').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    const role = document.getElementById('registerRole').value;
    
    if (!username || !email || !password) {
        showNotification('Please fill in all fields', 'error');
        return;
    }
    
    if (password.length < 8) {
        showNotification('Password must be at least 8 characters long', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/auth/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, email, password, role })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            showNotification('Registration successful! Please log in.', 'success');
            switchAuthTab('login');
            registerFormElement.reset();
        } else {
            showNotification(data.error || 'Registration failed', 'error');
        }
    } catch (error) {
        console.error('Registration error:', error);
        showNotification('Registration failed. Please try again.', 'error');
    }
}

// Flashcard generation (with auth check)
async function generateFlashcards() {
    if (!currentUser) {
        showNotification('Please log in to generate flashcards', 'error');
        openAuthModal('login');
        return;
    }
    
    const studyNotes = studyNotesInput.value.trim();
    
    if (!studyNotes) {
        showNotification('Please enter some study notes to generate flashcards.', 'error');
        return;
    }

    showLoadingModal();
    
    try {
        const response = await fetch('/api/generate-flashcards', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${accessToken}`
            },
            body: JSON.stringify({ study_notes: studyNotes })
        });

        const data = await response.json();
        
        if (response.status === 401) {
            // Token expired, try to refresh
            await refreshAccessToken();
            if (accessToken) {
                // Retry the request
                return generateFlashcards();
            } else {
                showNotification('Please log in again', 'error');
                logout();
                return;
            }
        }
        
        if (data.success) {
            currentFlashcards = data.flashcards;
            displayFlashcards();
            showNotification('Flashcards generated successfully!', 'success');
        } else {
            throw new Error(data.error || 'Failed to generate flashcards');
        }
    } catch (error) {
        console.error('Error generating flashcards:', error);
        showNotification('Failed to generate flashcards. Please try again.', 'error');
    } finally {
        hideLoadingModal();
    }
}

function displayFlashcards() {
    if (currentFlashcards.length === 0) {
        flashcardsDisplay.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-icon">
                    <i class="fas fa-lightbulb"></i>
                </div>
                <h3>No flashcards generated yet</h3>
                <p>Enter your study notes and click "Generate Flashcards" to get started!</p>
            </div>
        `;
        return;
    }

    currentCardIndex = 0;
    isCardFlipped = false;
    updateFlashcardDisplay();
}

function updateFlashcardDisplay() {
    const currentCard = currentFlashcards[currentCardIndex];
    
    flashcardsDisplay.innerHTML = `
        <div class="flashcard-container">
            <div class="flashcard-header">
                <h3>Generated Flashcards</h3>
                <div class="card-counter">
                    ${currentCardIndex + 1} / ${currentFlashcards.length}
                </div>
            </div>
            
            <div class="flashcard ${isCardFlipped ? 'flipped' : ''}" onclick="flipCard()">
                <div class="flashcard-inner">
                    <div class="flashcard-front">
                        <div class="card-content">
                            <h4>Question</h4>
                            <p>${currentCard.question}</p>
                        </div>
                    </div>
                    <div class="flashcard-back">
                        <div class="card-content">
                            <h4>Answer</h4>
                            <p>${currentCard.answer}</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="flashcard-controls">
                <button class="control-btn" onclick="previousCard()" ${currentCardIndex === 0 ? 'disabled' : ''}>
                    <i class="fas fa-chevron-left"></i> Previous
                </button>
                <button class="control-btn" onclick="flipCard()">
                    <i class="fas fa-sync-alt"></i> Flip
                </button>
                <button class="control-btn" onclick="nextCard()" ${currentCardIndex === currentFlashcards.length - 1 ? 'disabled' : ''}>
                    Next <i class="fas fa-chevron-right"></i>
                </button>
            </div>
            
            <div class="flashcard-actions">
                <button class="action-btn" onclick="shuffleCards()">
                    <i class="fas fa-random"></i> Shuffle
                </button>
                <button class="action-btn" onclick="exportCards()">
                    <i class="fas fa-download"></i> Export
                </button>
            </div>
        </div>
    `;
}

function flipCard() {
    isCardFlipped = !isCardFlipped;
    updateFlashcardDisplay();
}

function nextCard() {
    if (currentCardIndex < currentFlashcards.length - 1) {
        currentCardIndex++;
        isCardFlipped = false;
        updateFlashcardDisplay();
    }
}

function previousCard() {
    if (currentCardIndex > 0) {
        currentCardIndex--;
        isCardFlipped = false;
        updateFlashcardDisplay();
    }
}

function shuffleCards() {
    for (let i = currentFlashcards.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [currentFlashcards[i], currentFlashcards[j]] = [currentFlashcards[j], currentFlashcards[i]];
    }
    currentCardIndex = 0;
    isCardFlipped = false;
    updateFlashcardDisplay();
    showNotification('Cards shuffled!', 'success');
}

function exportCards() {
    const exportData = {
        flashcards: currentFlashcards,
        generatedAt: new Date().toISOString(),
        totalCards: currentFlashcards.length
    };
    
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'flashcards.json';
    a.click();
    URL.revokeObjectURL(url);
    
    showNotification('Flashcards exported successfully!', 'success');
}

// Subscription plans (with auth check)
async function loadSubscriptionPlans() {
    if (!currentUser) {
        showNotification('Please log in to view subscription plans', 'info');
        return;
    }
    
    try {
        const response = await fetch('/api/subscriptions/plans', {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        if (response.status === 401) {
            await refreshAccessToken();
            if (accessToken) {
                return loadSubscriptionPlans();
            } else {
                logout();
                return;
            }
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            console.log('Subscription plans loaded:', data.data);
        }
    } catch (error) {
        console.error('Error loading subscription plans:', error);
    }
}

function handlePlanSelection(button) {
    if (!currentUser) {
        showNotification('Please log in to select a plan', 'error');
        openAuthModal('login');
        return;
    }
    
    const planCard = button.closest('.plan-card');
    const planName = planCard.querySelector('h3').textContent;
    
    showNotification(`Selected ${planName}. Redirecting to payment...`, 'info');
    
    // Simulate payment process
    setTimeout(() => {
        showNotification('Payment processing would be handled here with Instablock integration.', 'info');
    }, 1000);
}

// Analytics data (with auth check)
async function loadAnalyticsData() {
    if (!currentUser) {
        showNotification('Please log in to view analytics', 'info');
        return;
    }
    
    try {
        const response = await fetch('/api/analytics/educator', {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        if (response.status === 401) {
            await refreshAccessToken();
            if (accessToken) {
                return loadAnalyticsData();
            } else {
                logout();
                return;
            }
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            console.log('Analytics data loaded:', data.data);
        }
    } catch (error) {
        console.error('Error loading analytics data:', error);
    }
}

// Community impact (with auth check)
async function loadCommunityData() {
    if (!currentUser) {
        showNotification('Please log in to view community data', 'info');
        return;
    }
    
    try {
        const response = await fetch('/api/community-impact/learning-rates', {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        if (response.status === 401) {
            await refreshAccessToken();
            if (accessToken) {
                return loadCommunityData();
            } else {
                logout();
                return;
            }
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            console.log('Community data loaded:', data.data);
        }
    } catch (error) {
        console.error('Error loading community data:', error);
    }
}

function handleParticipantRegistration(form) {
    if (!currentUser) {
        showNotification('Please log in to register participants', 'error');
        openAuthModal('login');
        return;
    }
    
    const formData = new FormData(form);
    const participantData = {
        name: formData.get('name') || form.querySelector('input[type="text"]').value,
        ageGroup: formData.get('ageGroup') || form.querySelector('select').value,
        community: formData.get('community') || form.querySelectorAll('input[type="text"]')[1].value
    };
    
    // Simulate API call
    setTimeout(() => {
        showNotification('Participant registered successfully!', 'success');
        form.reset();
    }, 1000);
}

function handleAssessmentRecording(form) {
    if (!currentUser) {
        showNotification('Please log in to record assessments', 'error');
        openAuthModal('login');
        return;
    }
    
    const formData = new FormData(form);
    const assessmentData = {
        participantId: formData.get('participantId') || form.querySelector('input[type="text"]').value,
        topic: formData.get('topic') || form.querySelector('select').value,
        score: formData.get('score') || form.querySelector('input[type="number"]').value
    };
    
    // Simulate API call
    setTimeout(() => {
        showNotification('Assessment recorded successfully!', 'success');
        form.reset();
    }, 1000);
}

// Utility functions
function showLoadingModal() {
    loadingModal.style.display = 'flex';
}

function hideLoadingModal() {
    loadingModal.style.display = 'none';
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
        </div>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${getNotificationColor(type)};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        z-index: 3000;
        transform: translateX(100%);
        transition: transform 0.3s ease;
        max-width: 400px;
    `;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Remove after 5 seconds
    setTimeout(() => {
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 5000);
}

function getNotificationIcon(type) {
    switch (type) {
        case 'success': return 'check-circle';
        case 'error': return 'exclamation-circle';
        case 'warning': return 'exclamation-triangle';
        default: return 'info-circle';
    }
}

function getNotificationColor(type) {
    switch (type) {
        case 'success': return '#4ecdc4';
        case 'error': return '#ff6b6b';
        case 'warning': return '#ffa726';
        default: return '#45b7d1';
    }
}

// Add CSS for flashcard display
const flashcardStyles = `
    .flashcard-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 2rem;
    }
    
    .flashcard-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        margin-bottom: 1rem;
    }
    
    .flashcard-header h3 {
        font-size: 1.5rem;
        font-weight: 600;
        color: #333;
    }
    
    .card-counter {
        background: #4ecdc4;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
    }
    
    .flashcard {
        width: 100%;
        max-width: 500px;
        height: 300px;
        perspective: 1000px;
        cursor: pointer;
    }
    
    .flashcard-inner {
        position: relative;
        width: 100%;
        height: 100%;
        text-align: center;
        transition: transform 0.6s;
        transform-style: preserve-3d;
    }
    
    .flashcard.flipped .flashcard-inner {
        transform: rotateY(180deg);
    }
    
    .flashcard-front,
    .flashcard-back {
        position: absolute;
        width: 100%;
        height: 100%;
        backface-visibility: hidden;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    }
    
    .flashcard-front {
        background: linear-gradient(45deg, #4ecdc4, #45b7d1);
        color: white;
    }
    
    .flashcard-back {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
        color: white;
        transform: rotateY(180deg);
    }
    
    .card-content {
        padding: 2rem;
        max-width: 90%;
    }
    
    .card-content h4 {
        font-size: 1.2rem;
        margin-bottom: 1rem;
        opacity: 0.9;
    }
    
    .card-content p {
        font-size: 1.1rem;
        line-height: 1.6;
    }
    
    .flashcard-controls {
        display: flex;
        gap: 1rem;
        align-items: center;
    }
    
    .control-btn {
        background: white;
        color: #333;
        border: 2px solid #4ecdc4;
        padding: 0.75rem 1.5rem;
        border-radius: 25px;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .control-btn:hover:not(:disabled) {
        background: #4ecdc4;
        color: white;
        transform: translateY(-2px);
    }
    
    .control-btn:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    
    .flashcard-actions {
        display: flex;
        gap: 1rem;
    }
    
    .action-btn {
        background: linear-gradient(45deg, #4ecdc4, #45b7d1);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 25px;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .action-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(78, 205, 196, 0.3);
    }
    
    .notification-content {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .notification-content i {
        font-size: 1.2rem;
    }
`;

// Inject styles
const styleSheet = document.createElement('style');
styleSheet.textContent = flashcardStyles;
document.head.appendChild(styleSheet);
