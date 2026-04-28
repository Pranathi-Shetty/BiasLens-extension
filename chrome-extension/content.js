/**
 * BiasLens Content Script
 * Injects into hiring platforms and detects AI decisions for bias analysis
 */

(function() {
    'use strict';

    const BACKEND_URL = 'http://localhost:8000';
    
    // State
    let currentAnalysis = null;
    let overlayVisible = false;

    // Create and inject overlay
    function createOverlay() {
        const overlay = document.createElement('div');
        overlay.id = 'biaslens-overlay';
        overlay.innerHTML = `
            <div class="biaslens-container">
                <div class="biaslens-header">
                    <div class="biaslens-logo">
                        <span class="logo-icon">🔍</span>
                        <span class="logo-text">BiasLens</span>
                    </div>
                    <button class="biaslens-close" id="biaslens-close">×</button>
                </div>
                
                <div class="biaslens-content" id="biaslens-content">
                    <div class="biaslens-waiting">
                        <p>Waiting for AI decision...</p>
                        <p class="hint">Submit a candidate application to analyze</p>
                    </div>
                </div>
            </div>
        `;
        document.body.appendChild(overlay);

        // Close button handler
        document.getElementById('biaslens-close').addEventListener('click', toggleOverlay);

        return overlay;
    }

    // Create toggle button
    function createToggleButton() {
        const btn = document.createElement('button');
        btn.id = 'biaslens-toggle';
        btn.innerHTML = '🔍';
        btn.title = 'BiasLens - AI Bias Detector';
        btn.addEventListener('click', toggleOverlay);
        document.body.appendChild(btn);
        return btn;
    }

    function toggleOverlay() {
        const overlay = document.getElementById('biaslens-overlay');
        overlayVisible = !overlayVisible;
        overlay.classList.toggle('visible', overlayVisible);
    }

    // Update overlay with analysis results
    function updateOverlay(analysis) {
        const content = document.getElementById('biaslens-content');
        
        const biasLevel = getBiasLevel(analysis.bias_score);
        const biasColor = getBiasColor(biasLevel);

        content.innerHTML = `
            <div class="biaslens-score-section">
                <div class="bias-meter">
                    <div class="bias-meter-fill" style="width: ${analysis.bias_score}%; background: ${biasColor};"></div>
                </div>
                <div class="bias-score-display">
                    <span class="score-number" style="color: ${biasColor};">${analysis.bias_score}</span>
                    <span class="score-label">/ 100</span>
                </div>
                <div class="bias-level" style="background: ${biasColor}20; color: ${biasColor}; border: 1px solid ${biasColor};">
                    ${biasLevel.toUpperCase()} BIAS
                </div>
            </div>

            <div class="biaslens-decision-summary">
                <h4>Decision Analyzed</h4>
                <p><strong>${analysis.candidate.name}</strong></p>
                <p>Outcome: <span class="outcome-badge ${analysis.decision.outcome}">${analysis.decision.outcome.toUpperCase()}</span></p>
            </div>

            <div class="biaslens-flags" id="biaslens-flags">
                <h4>⚠️ Bias Indicators</h4>
                ${analysis.bias_flags.map(flag => `
                    <div class="flag-item">
                        <span class="flag-icon">•</span>
                        <span>${flag}</span>
                    </div>
                `).join('')}
            </div>

            <div class="biaslens-actions">
                <button class="biaslens-btn primary" id="btn-explain">
                    💡 Explain Bias
                </button>
                <button class="biaslens-btn secondary" id="btn-receipt">
                    📄 Generate Receipt
                </button>
            </div>

            <div class="biaslens-explanation" id="biaslens-explanation" style="display: none;">
                <h4>AI Explanation</h4>
                <div class="explanation-content" id="explanation-content"></div>
            </div>

            <div class="biaslens-receipt-link" id="biaslens-receipt-link" style="display: none;">
                <a href="#" id="receipt-download" target="_blank">📥 Download Bias Receipt (PDF)</a>
            </div>
        `;

        // Add button handlers
        document.getElementById('btn-explain').addEventListener('click', () => fetchExplanation(analysis));
        document.getElementById('btn-receipt').addEventListener('click', () => generateReceipt(analysis));

        // Show overlay automatically
        if (!overlayVisible) {
            toggleOverlay();
        }
    }

    function getBiasLevel(score) {
        if (score >= 70) return 'high';
        if (score >= 40) return 'medium';
        return 'low';
    }

    function getBiasColor(level) {
        const colors = {
            low: '#4CAF50',
            medium: '#FFC107',
            high: '#F44336'
        };
        return colors[level];
    }

    // Fetch AI explanation
    async function fetchExplanation(analysis) {
        const btn = document.getElementById('btn-explain');
        const explanationDiv = document.getElementById('biaslens-explanation');
        const explanationContent = document.getElementById('explanation-content');

        btn.disabled = true;
        btn.textContent = '⏳ Analyzing...';
        explanationDiv.style.display = 'block';
        explanationContent.innerHTML = '<p class="loading">Generating AI explanation...</p>';

        try {
            const response = await fetch(`${BACKEND_URL}/explain`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    candidate: analysis.candidate,
                    decision: analysis.decision,
                    bias_score: analysis.bias_score,
                    bias_flags: analysis.bias_flags,
                    counterfactuals: analysis.counterfactuals
                })
            });

            if (!response.ok) throw new Error('Failed to get explanation');

            const data = await response.json();
            explanationContent.innerHTML = `<p>${data.explanation}</p>`;
            
            // Update stored analysis
            currentAnalysis.explanation = data.explanation;

        } catch (error) {
            explanationContent.innerHTML = `<p class="error">Error: ${error.message}</p>`;
        } finally {
            btn.disabled = false;
            btn.textContent = '💡 Explain Bias';
        }
    }

    // Generate bias receipt
    async function generateReceipt(analysis) {
        const btn = document.getElementById('btn-receipt');
        const receiptDiv = document.getElementById('biaslens-receipt-link');
        const downloadLink = document.getElementById('receipt-download');

        btn.disabled = true;
        btn.textContent = '⏳ Generating...';

        try {
            const response = await fetch(`${BACKEND_URL}/generate-receipt`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    candidate: analysis.candidate,
                    decision: analysis.decision,
                    bias_score: analysis.bias_score,
                    bias_flags: analysis.bias_flags,
                    counterfactuals: analysis.counterfactuals,
                    explanation: currentAnalysis.explanation || 'No explanation generated yet.'
                })
            });

            if (!response.ok) throw new Error('Failed to generate receipt');

            const data = await response.json();
            downloadLink.href = data.download_url;
            receiptDiv.style.display = 'block';

        } catch (error) {
            alert(`Error generating receipt: ${error.message}`);
        } finally {
            btn.disabled = false;
            btn.textContent = '📄 Generate Receipt';
        }
    }

    // Analyze decision for bias
    async function analyzeDecision(candidate, decision) {
        const content = document.getElementById('biaslens-content');
        content.innerHTML = '<div class="biaslens-loading"><p>🔍 Analyzing for bias...</p></div>';

        if (!overlayVisible) {
            toggleOverlay();
        }

        try {
            const response = await fetch(`${BACKEND_URL}/analyze-bias`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ candidate, decision })
            });

            if (!response.ok) throw new Error('Analysis failed');

            const analysis = await response.json();
            currentAnalysis = analysis;
            updateOverlay(analysis);

        } catch (error) {
            content.innerHTML = `
                <div class="biaslens-error">
                    <p>❌ Analysis Error</p>
                    <p class="hint">${error.message}</p>
                    <p class="hint">Make sure the backend is running at ${BACKEND_URL}</p>
                </div>
            `;
        }
    }

    // Listen for decision events from the mock platform
    function setupListeners() {
        // Custom event listener
        window.addEventListener('biaslens-decision-ready', (e) => {
            const { candidate, decision } = e.detail;
            analyzeDecision(candidate, decision);
        });

        // Also poll for data changes (fallback)
        const observer = new MutationObserver(() => {
            const dataEl = document.getElementById('biaslens-data');
            if (dataEl) {
                const candidateData = dataEl.getAttribute('data-candidate');
                const decisionData = dataEl.getAttribute('data-decision');
                
                if (candidateData && decisionData) {
                    const candidate = JSON.parse(candidateData);
                    const decision = JSON.parse(decisionData);
                    
                    // Check if this is new data
                    const dataKey = `${candidate.name}-${decision.timestamp}`;
                    if (dataKey !== observer.lastDataKey) {
                        observer.lastDataKey = dataKey;
                        analyzeDecision(candidate, decision);
                    }
                }
            }
        });

        observer.observe(document.body, { 
            attributes: true, 
            subtree: true, 
            attributeFilter: ['data-candidate', 'data-decision'] 
        });
    }

    // Initialize
    function init() {
        createOverlay();
        createToggleButton();
        setupListeners();
        console.log('🔍 BiasLens initialized');
    }

    // Wait for DOM
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
