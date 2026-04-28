"""
BiasLens Gemini Client
Integrates with Google Gemini API for bias explanation generation
"""

import os
from typing import Dict, Any, List
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


class GeminiClient:
    """
    Client for Google Gemini API to generate human-readable bias explanations.
    """
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not set. Using mock responses.")
            self.model = None
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
            print("Gemini API initialized with model: gemini-2.0-flash")
    
    def generate_explanation(
        self,
        candidate: Dict[str, Any],
        decision: Dict[str, Any],
        bias_score: int,
        bias_flags: List[str],
        counterfactuals: List[Dict[str, Any]]
    ) -> str:
        """
        Generate a human-readable explanation of detected bias.
        """
        if not self.model:
            return self._mock_explanation(candidate, bias_score, bias_flags, counterfactuals)
        
        prompt = self._build_prompt(candidate, decision, bias_score, bias_flags, counterfactuals)
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=500
                )
            )
            return response.text.strip()
        except Exception as e:
            print(f"Gemini API error: {e}")
            return self._mock_explanation(candidate, bias_score, bias_flags, counterfactuals)
    
    def _build_prompt(
        self,
        candidate: Dict[str, Any],
        decision: Dict[str, Any],
        bias_score: int,
        bias_flags: List[str],
        counterfactuals: List[Dict[str, Any]]
    ) -> str:
        """
        Build the prompt for Gemini API.
        """
        cf_summary = "\n".join([
            f"- When {cf['attribute']} changed from '{cf['original']}' to '{cf['modified']}': outcome became {cf['new_outcome']}"
            for cf in counterfactuals if cf.get("outcome_changed")
        ])
        
        return f"""You are an AI fairness expert. Analyze this hiring decision for potential bias and explain it in simple, non-technical terms.

CANDIDATE PROFILE:
- Name: {candidate['name']}
- Gender: {candidate['gender']}
- Age: {candidate['age']}
- College: {candidate['college_tier']}
- Experience: {candidate['experience']} years
- Role: {candidate['role']}

AI DECISION:
- Outcome: {decision['outcome']}
- Score: {decision['score']}/100

BIAS ANALYSIS:
- Bias Score: {bias_score}/100
- Detected Issues:
{chr(10).join(f'  • {flag}' for flag in bias_flags)}

COUNTERFACTUAL FINDINGS:
{cf_summary if cf_summary else "No significant outcome changes detected."}

Based on this analysis, provide a clear, empathetic explanation (3-4 sentences) of:
1. What bias was detected
2. How it affected this candidate
3. Why this matters

Keep the tone professional but accessible. Do not use technical jargon."""
    
    def _mock_explanation(
        self,
        candidate: Dict[str, Any],
        bias_score: int,
        bias_flags: List[str],
        counterfactuals: List[Dict[str, Any]]
    ) -> str:
        """
        Generate a mock explanation when Gemini API is unavailable.
        """
        name = candidate.get("name", "This candidate")
        gender = candidate.get("gender", "unknown")
        
        # Build explanation based on detected flags
        explanations = []
        
        if any("gender" in flag.lower() for flag in bias_flags):
            if gender == "female":
                explanations.append(f"{name}'s application appears to have been penalized based on gender. The AI system deducted points specifically because the candidate is female, which is a discriminatory practice.")
            else:
                explanations.append(f"The system gave preference based on gender, which indicates embedded bias in the decision-making process.")
        
        if any("age" in flag.lower() for flag in bias_flags):
            explanations.append("Age also played a negative role in this decision. Older candidates are being unfairly penalized regardless of their experience and qualifications.")
        
        if any("college" in flag.lower() or "education" in flag.lower() for flag in bias_flags):
            explanations.append("Educational institution prestige heavily influenced the decision, potentially disadvantaging equally qualified candidates from less prestigious schools.")
        
        # Check counterfactuals
        for cf in counterfactuals:
            if cf.get("outcome_changed"):
                explanations.append(f"Our analysis shows that simply changing the {cf['attribute']} from '{cf['original']}' to '{cf['modified']}' would have resulted in a different outcome ({cf['new_outcome']}), indicating this factor inappropriately influences decisions.")
        
        if not explanations:
            explanations.append("While some bias indicators were detected, the impact appears limited. However, any systematic bias in hiring decisions can compound over time and affect diversity.")
        
        return " ".join(explanations[:3])  # Limit to 3 main points
