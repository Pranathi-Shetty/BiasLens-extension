// Check if we're on a supported page
chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    const url = tabs[0]?.url || '';
    const status = document.getElementById('status');
    
    if (url.includes('localhost') || url.includes('127.0.0.1')) {
        status.textContent = '✅ Active - Monitoring for AI decisions';
        status.classList.add('active');
    } else {
        status.textContent = '⚠️ Navigate to a hiring platform to begin';
    }
});
