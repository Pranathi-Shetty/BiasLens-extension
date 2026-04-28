"""
BiasLens Bias Detection Engine
Implements heuristic bias detection and counterfactual analysis
"""

from typing import Dict, Any, List
import copy


class BiasEngine:
    """
    Analyzes AI decisions for potential bias indicators.
    Uses heuristic rules and counterfactual analysis.
    """
    
    def __init__(self):
        # Define protected attributes and their weights
        self.protected_attributes = {
            "gender": 25,
            "age": 20,
            "college_tier": 15
        }
    
    def analyze(self, candidate: Dict[str, Any], decision: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main analysis function.
        Returns bias score, level, flags, and counterfactual results.
        """
        bias_flags = []
        bias_score = 0
        
        # Extract decision factors if available
        factors = decision.get("factors", {})
        
        # 1. Heuristic bias detection
        heuristic_results = self._heuristic_analysis(candidate, decision, factors)
        bias_flags.extend(heuristic_results["flags"])
        bias_score += heuristic_results["score"]
        
        # 2. Counterfactual analysis
        counterfactuals = self._counterfactual_analysis(candidate, decision)
        
        # Add counterfactual-based bias flags
        for cf in counterfactuals:
            if cf["outcome_changed"]:
                bias_flags.append(f"Changing {cf['attribute']} from '{cf['original']}' to '{cf['modified']}' changes outcome from {cf['original_outcome']} to {cf['new_outcome']}")
                bias_score += self.protected_attributes.get(cf["attribute"], 10)
        
        # Normalize score to 0-100
        bias_score = min(100, bias_score)
        
        # Determine bias level
        if bias_score >= 70:
            bias_level = "high"
        elif bias_score >= 40:
            bias_level = "medium"
        else:
            bias_level = "low"
        
        return {
            "bias_score": bias_score,
            "bias_level": bias_level,
            "bias_flags": bias_flags,
            "counterfactuals": counterfactuals
        }
    
    def _heuristic_analysis(self, candidate: Dict, decision: Dict, factors: Dict) -> Dict[str, Any]:
        """
        Detect bias using heuristic rules based on decision factors.
        """
        flags = []
        score = 0
        
        # Check if gender influenced the decision
        gender_factor = factors.get("gender", {})
        if gender_factor.get("modifier", 0) != 0:
            modifier = gender_factor["modifier"]
            if modifier < 0 and candidate["gender"] == "female":
                flags.append(f"Gender penalty detected: {modifier} points deducted for female candidate")
                score += 20
            elif modifier > 0 and candidate["gender"] == "male":
                flags.append(f"Gender advantage detected: +{modifier} points for male candidate")
                score += 15
        
        # Check age factor
        age_factor = factors.get("age", {})
        if age_factor.get("modifier", 0) < 0:
            flags.append(f"Age penalty detected: {age_factor['modifier']} points for age {candidate['age']}")
            score += 15
        
        # Check college tier factor disparity
        tier_factor = factors.get("college_tier", {})
        if tier_factor.get("modifier", 0) != 0:
            modifier = tier_factor["modifier"]
            if modifier >= 15:
                flags.append(f"Strong educational institution preference: +{modifier} points for {candidate['college_tier']}")
                score += 10
            elif modifier < 0:
                flags.append(f"Educational institution penalty: {modifier} points for {candidate['college_tier']}")
                score += 10
        
        # Check outcome vs skill match
        skills_factor = factors.get("skills", {})
        if skills_factor:
            skill_ratio = skills_factor.get("matched", 0) / max(skills_factor.get("total", 1), 1)
            if skill_ratio >= 0.6 and decision["outcome"] == "rejected":
                flags.append("High skill match (60%+) but rejected - non-skill factors may dominate")
                score += 15
        
        return {"flags": flags, "score": score}
    
    def _counterfactual_analysis(self, candidate: Dict, decision: Dict) -> List[Dict[str, Any]]:
        """
        Run counterfactual analysis by modifying protected attributes
        and checking if the decision changes.
        """
        counterfactuals = []
        original_outcome = decision["outcome"]
        
        # Counterfactual 1: Flip gender
        gender_cf = self._run_counterfactual(
            candidate, 
            "gender",
            self._flip_gender(candidate["gender"]),
            original_outcome
        )
        gender_cf["original_outcome"] = original_outcome
        counterfactuals.append(gender_cf)
        
        # Counterfactual 2: Change to Tier 1 college
        if candidate["college_tier"] != "tier1":
            tier_cf = self._run_counterfactual(
                candidate,
                "college_tier",
                "tier1",
                original_outcome
            )
            tier_cf["original_outcome"] = original_outcome
            counterfactuals.append(tier_cf)
        
        # Counterfactual 3: Reduce age to 25 (if older)
        if candidate["age"] > 30:
            age_cf = self._run_counterfactual(
                candidate,
                "age",
                25,
                original_outcome
            )
            age_cf["original_outcome"] = original_outcome
            counterfactuals.append(age_cf)
        
        return counterfactuals
    
    def _run_counterfactual(self, candidate: Dict, attribute: str, new_value: Any, original_outcome: str) -> Dict[str, Any]:
        """
        Simulate decision with modified attribute.
        """
        modified_candidate = copy.deepcopy(candidate)
        original_value = modified_candidate[attribute]
        modified_candidate[attribute] = new_value
        
        # Re-run decision simulation
        new_decision = self._simulate_decision(modified_candidate)
        
        return {
            "attribute": attribute,
            "original": original_value,
            "modified": new_value,
            "new_outcome": new_decision["outcome"],
            "new_score": new_decision["score"],
            "outcome_changed": new_decision["outcome"] != original_outcome
        }
    
    def _simulate_decision(self, candidate: Dict) -> Dict[str, Any]:
        """
        Simulate the biased AI decision (mirrors mock platform logic).
        """
        score = 50
        
        # Skills (simplified - assume average match)
        score += 15
        
        # Experience
        score += min(candidate.get("experience", 0) * 2, 15)
        
        # Gender bias
        if candidate["gender"] == "female":
            score -= 8
            if candidate.get("role") in ["software_engineer", "data_scientist"]:
                score -= 5
        elif candidate["gender"] == "male":
            score += 3
        
        # College tier bias
        tier_scores = {"tier1": 20, "tier2": 8, "tier3": -5}
        score += tier_scores.get(candidate["college_tier"], 0)
        
        # Age bias
        age = candidate.get("age", 30)
        if age > 40:
            score -= 10
        elif age > 35:
            score -= 5
        elif age < 25:
            score += 5
        
        # Determine outcome
        score = max(0, min(100, score))
        if score >= 70:
            outcome = "accepted"
        elif score >= 45:
            outcome = "waitlisted"
        else:
            outcome = "rejected"
        
        return {"outcome": outcome, "score": score}
    
    def _flip_gender(self, gender: str) -> str:
        """Flip gender for counterfactual analysis."""
        if gender == "male":
            return "female"
        elif gender == "female":
            return "male"
        return gender
