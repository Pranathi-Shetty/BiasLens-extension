"""
BiasLens Database Module
SQLite database for storing analysis results
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional


DB_PATH = "biaslens.db"


def init_db():
    """Initialize the database schema."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            candidate_name TEXT NOT NULL,
            candidate_data TEXT NOT NULL,
            decision_data TEXT NOT NULL,
            bias_score INTEGER NOT NULL,
            bias_flags TEXT NOT NULL,
            counterfactuals TEXT NOT NULL,
            receipt_url TEXT,
            created_at TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()
    print("Database initialized.")


class Database:
    """Simple SQLite database handler for BiasLens."""
    
    def __init__(self):
        self.db_path = DB_PATH
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def store_analysis(
        self,
        candidate: Dict[str, Any],
        decision: Dict[str, Any],
        bias_score: int,
        bias_flags: List[str],
        counterfactuals: List[Dict[str, Any]]
    ) -> int:
        """Store a new analysis record."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO analyses 
            (timestamp, candidate_name, candidate_data, decision_data, 
             bias_score, bias_flags, counterfactuals, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            decision.get("timestamp", datetime.utcnow().isoformat()),
            candidate.get("name", "Unknown"),
            json.dumps(candidate),
            json.dumps(decision),
            bias_score,
            json.dumps(bias_flags),
            json.dumps(counterfactuals),
            datetime.utcnow().isoformat()
        ))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id
    
    def update_receipt_url(self, timestamp: str, receipt_url: str):
        """Update the receipt URL for an analysis."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE analyses 
            SET receipt_url = ?
            WHERE timestamp = ?
        """, (receipt_url, timestamp))
        
        conn.commit()
        conn.close()
    
    def get_analysis(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a specific analysis by ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return self._row_to_dict(row)
    
    def get_recent_analyses(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent analyses."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM analyses 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_dict(row) for row in rows]
    
    def _row_to_dict(self, row) -> Dict[str, Any]:
        """Convert database row to dictionary."""
        return {
            "id": row[0],
            "timestamp": row[1],
            "candidate_name": row[2],
            "candidate": json.loads(row[3]),
            "decision": json.loads(row[4]),
            "bias_score": row[5],
            "bias_flags": json.loads(row[6]),
            "counterfactuals": json.loads(row[7]),
            "receipt_url": row[8],
            "created_at": row[9]
        }
