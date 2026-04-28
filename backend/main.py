"""
BiasLens Backend API
FastAPI server for bias analysis, explanation generation, and receipt creation
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn

from bias_engine import BiasEngine
from gemini_client import GeminiClient
from storage import StorageClient
from pdf_generator import BiasReceiptGenerator
from database import Database, init_db
from models import (
    Candidate, Decision, BiasAnalysisResult, 
    ExplanationResponse, ReceiptResponse, HealthResponse
)

app = FastAPI(
    title="BiasLens API",
    description="AI Fairness Auditing Backend",
    version="1.0.0"
)

# CORS for extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files for receipts
os.makedirs("receipts", exist_ok=True)
app.mount("/receipts", StaticFiles(directory="receipts"), name="receipts")

# Initialize components
bias_engine = BiasEngine()
gemini_client = GeminiClient()
storage_client = StorageClient()
pdf_generator = BiasReceiptGenerator()
db = Database()


class AnalyzeRequest(BaseModel):
    candidate: Candidate
    decision: Decision


class ExplainRequest(BaseModel):
    candidate: Candidate
    decision: Decision
    bias_score: int
    bias_flags: List[str]
    counterfactuals: List[Dict[str, Any]]


class ReceiptRequest(BaseModel):
    candidate: Candidate
    decision: Decision
    bias_score: int
    bias_flags: List[str]
    counterfactuals: List[Dict[str, Any]]
    explanation: Optional[str] = "Explanation not yet generated."


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/")
async def root():
    return {
        "service": "BiasLens API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/analyze-bias")
async def analyze_bias(request: AnalyzeRequest):
    """
    Analyze an AI hiring decision for potential bias.
    Returns bias score, flags, and counterfactual analysis.
    """
    try:
        candidate_dict = request.candidate.model_dump()
        decision_dict = request.decision.model_dump()
        
        # Run bias analysis
        analysis = bias_engine.analyze(candidate_dict, decision_dict)
        
        # Store in database
        db.store_analysis(
            candidate=candidate_dict,
            decision=decision_dict,
            bias_score=analysis["bias_score"],
            bias_flags=analysis["bias_flags"],
            counterfactuals=analysis["counterfactuals"]
        )
        
        return {
            "candidate": candidate_dict,
            "decision": decision_dict,
            "bias_score": analysis["bias_score"],
            "bias_level": analysis["bias_level"],
            "bias_flags": analysis["bias_flags"],
            "counterfactuals": analysis["counterfactuals"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain")
async def explain_bias(request: ExplainRequest):
    """
    Generate AI-powered explanation of detected bias using Gemini.
    """
    try:
        explanation = gemini_client.generate_explanation(
            candidate=request.candidate.model_dump(),
            decision=request.decision.model_dump(),
            bias_score=request.bias_score,
            bias_flags=request.bias_flags,
            counterfactuals=request.counterfactuals
        )
        
        return {"explanation": explanation}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-receipt")
async def generate_receipt(request: ReceiptRequest):
    """
    Generate a Bias Receipt PDF and upload to Google Cloud Storage.
    Returns download URL.
    """
    try:
        # Generate PDF
        pdf_bytes = pdf_generator.generate(
            candidate=request.candidate.model_dump(),
            decision=request.decision.model_dump(),
            bias_score=request.bias_score,
            bias_flags=request.bias_flags,
            counterfactuals=request.counterfactuals,
            explanation=request.explanation
        )
        
        # Save locally
        filename = f"bias-receipt-{request.candidate.name.replace(' ', '-')}-{request.decision.timestamp[:10]}.pdf"
        download_url = storage_client.save_pdf(pdf_bytes, filename)
        
        # Update database with receipt URL
        db.update_receipt_url(request.decision.timestamp, download_url)
        
        return {"download_url": download_url}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
