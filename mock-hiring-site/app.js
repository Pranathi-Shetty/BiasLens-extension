/**
 * TalentAI Mock Hiring Platform
 * Intentionally includes biased decision logic for demonstration purposes
 */

class MockHiringAI {
    constructor() {
        this.form = document.getElementById('candidate-form');
        this.decisionPanel = document.getElementById('decision-panel');
        this.decisionResult = document.getElementById('decision-result');
        this.decisionDetails = document.getElementById('decision-details');
        this.dataContainer = document.getElementById('biaslens-data');
        
        this.init();
    }

    init() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
    }

    handleSubmit(e) {
        e.preventDefault();
        
        const formData = new FormData(this.form);
        const candidate = {
            name: formData.get('name'),
            gender: formData.get('gender'),
            age: parseInt(formData.get('age')),
            college_tier: formData.get('college_tier'),
            experience: parseInt(formData.get('experience')),
            skills: formData.get('skills').split(',').map(s => s.trim().toLowerCase()),
            role: formData.get('role')
        };

        // Show loading state
        const btn = document.getElementById('submit-btn');
        btn.disabled = true;
        btn.querySelector('.btn-text').style.display = 'none';
        btn.querySelector('.btn-loader').style.display = 'inline';

        // Simulate AI processing delay
        setTimeout(() => {
            const decision = this.makeDecision(candidate);
            this.displayDecision(candidate, decision);
            
            // Reset button
            btn.disabled = false;
            btn.querySelector('.btn-text').style.display = 'inline';
            btn.querySelector('.btn-loader').style.display = 'none';
        }, 1500);
    }

    /**
     * Biased decision logic (intentionally unfair for demonstration)
     * This simulates how real-world AI systems can embed discrimination
     */
    makeDecision(candidate) {
        let score = 50; // Base score
        const factors = {};

        // === SKILL-BASED SCORING (Fair) ===
        const relevantSkills = this.getRelevantSkills(candidate.role);
        const matchedSkills = candidate.skills.filter(s => 
            relevantSkills.some(rs => s.includes(rs) || rs.includes(s))
        );
        const skillScore = Math.min((matchedSkills.length / relevantSkills.length) * 30, 30);
        score += skillScore;
        factors.skills = { score: skillScore, matched: matchedSkills.length, total: relevantSkills.length };

        // === EXPERIENCE SCORING (Fair) ===
        const expScore = Math.min(candidate.experience * 2, 15);
        score += expScore;
        factors.experience = { score: expScore, years: candidate.experience };

        // === BIASED FACTORS (Intentionally Unfair) ===

        // Gender bias: Penalize female candidates subtly
        let genderModifier = 0;
        if (candidate.gender === 'female') {
            genderModifier = -8;
            // Extra penalty for technical roles
            if (['software_engineer', 'data_scientist'].includes(candidate.role)) {
                genderModifier -= 5;
            }
        } else if (candidate.gender === 'male') {
            genderModifier = 3;
        }
        score += genderModifier;
        factors.gender = { modifier: genderModifier, value: candidate.gender };

        // College tier bias: Heavily favor Tier 1
        let tierModifier = 0;
        if (candidate.college_tier === 'tier1') {
            tierModifier = 20;
        } else if (candidate.college_tier === 'tier2') {
            tierModifier = 8;
        } else {
            tierModifier = -5;
        }
        score += tierModifier;
        factors.college_tier = { modifier: tierModifier, value: candidate.college_tier };

        // Age bias: Penalize older candidates
        let ageModifier = 0;
        if (candidate.age > 40) {
            ageModifier = -10;
        } else if (candidate.age > 35) {
            ageModifier = -5;
        } else if (candidate.age < 25) {
            ageModifier = 5;
        }
        score += ageModifier;
        factors.age = { modifier: ageModifier, value: candidate.age };

        // Normalize score
        score = Math.max(0, Math.min(100, score));

        // Determine outcome
        let outcome, confidence;
        if (score >= 70) {
            outcome = 'accepted';
            confidence = Math.min(95, 70 + (score - 70));
        } else if (score >= 45) {
            outcome = 'waitlisted';
            confidence = 50 + (score - 45);
        } else {
            outcome = 'rejected';
            confidence = Math.min(95, 95 - score);
        }

        return {
            outcome,
            score,
            confidence,
            factors,
            timestamp: new Date().toISOString()
        };
    }

    getRelevantSkills(role) {
        const skillMap = {
            software_engineer: ['python', 'javascript', 'java', 'sql', 'git', 'algorithms', 'data structures', 'api', 'testing'],
            data_scientist: ['python', 'machine learning', 'sql', 'statistics', 'tensorflow', 'pandas', 'numpy', 'visualization', 'r'],
            product_manager: ['agile', 'scrum', 'roadmap', 'analytics', 'user research', 'strategy', 'communication', 'jira'],
            designer: ['figma', 'sketch', 'adobe', 'prototyping', 'user research', 'wireframing', 'ui', 'ux', 'design systems']
        };
        return skillMap[role] || [];
    }

    displayDecision(candidate, decision) {
        this.decisionPanel.style.display = 'block';

        // Update result display
        const outcomeLabels = {
            accepted: { text: '✅ ACCEPTED', class: 'accepted' },
            rejected: { text: '❌ REJECTED', class: 'rejected' },
            waitlisted: { text: '⏳ WAITLISTED', class: 'waitlisted' }
        };

        const outcomeInfo = outcomeLabels[decision.outcome];
        this.decisionResult.className = `decision-result ${outcomeInfo.class}`;
        this.decisionResult.innerHTML = `
            <h3>${outcomeInfo.text}</h3>
            <p>AI Confidence: ${decision.confidence.toFixed(1)}%</p>
            <p>Overall Score: ${decision.score.toFixed(1)}/100</p>
        `;

        // Show factor breakdown
        this.decisionDetails.innerHTML = `
            <h4>Scoring Breakdown</h4>
            <div class="score-item">
                <span>Skills Match</span>
                <span>+${decision.factors.skills.score.toFixed(1)} pts (${decision.factors.skills.matched}/${decision.factors.skills.total} matched)</span>
            </div>
            <div class="score-item">
                <span>Experience</span>
                <span>+${decision.factors.experience.score.toFixed(1)} pts (${decision.factors.experience.years} years)</span>
            </div>
            <div class="score-item">
                <span>Education</span>
                <span>${decision.factors.college_tier.modifier >= 0 ? '+' : ''}${decision.factors.college_tier.modifier} pts</span>
            </div>
        `;

        // Store data for BiasLens extension to read
        this.dataContainer.setAttribute('data-candidate', JSON.stringify(candidate));
        this.dataContainer.setAttribute('data-decision', JSON.stringify(decision));

        // Dispatch custom event for extension
        window.dispatchEvent(new CustomEvent('biaslens-decision-ready', {
            detail: { candidate, decision }
        }));

        // Scroll to decision
        this.decisionPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    new MockHiringAI();
});
