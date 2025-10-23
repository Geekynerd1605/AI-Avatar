from typing import Dict, Any, Optional, List
import asyncio
import json
import sqlite3
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages avatar sessions and their state"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.db_path = "data/sessions.db"
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for session persistence"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                script TEXT NOT NULL,
                avatar_path TEXT NOT NULL,
                background_path TEXT NOT NULL,
                logo_path TEXT,
                status TEXT NOT NULL,
                progress REAL DEFAULT 0.0,
                current_step TEXT DEFAULT 'idle',
                error TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    async def initialize(self):
        """Initialize session manager"""
        logger.info("Session manager initialized")
    
    async def cleanup(self):
        """Cleanup session manager"""
        logger.info("Session manager cleanup complete")
    
    async def create_session(self, session_data: Dict[str, Any]) -> str:
        """Create a new session"""
        session_id = session_data["session_id"]
        
        # Store in memory
        self.sessions[session_id] = session_data
        
        # Store in database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO sessions 
            (session_id, script, avatar_path, background_path, logo_path, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            session_data["script"],
            session_data["avatar_path"],
            session_data["background_path"],
            session_data["logo_path"],
            session_data["status"]
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Created session: {session_id}")
        return session_id
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        if session_id in self.sessions:
            return self.sessions[session_id]
        
        # Try to load from database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM sessions WHERE session_id = ?
        """, (session_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            session_data = {
                "session_id": row[0],
                "script": row[1],
                "avatar_path": row[2],
                "background_path": row[3],
                "logo_path": row[4],
                "status": row[5],
                "progress": row[6],
                "current_step": row[7],
                "error": row[8],
                "created_at": row[9],
                "updated_at": row[10]
            }
            self.sessions[session_id] = session_data
            return session_data
        
        return None
    
    async def update_session_status(
        self, 
        session_id: str, 
        status: str,
        progress: Optional[float] = None,
        current_step: Optional[str] = None,
        error: Optional[str] = None
    ):
        """Update session status"""
        if session_id not in self.sessions:
            return
        
        self.sessions[session_id]["status"] = status
        if progress is not None:
            self.sessions[session_id]["progress"] = progress
        if current_step is not None:
            self.sessions[session_id]["current_step"] = current_step
        if error is not None:
            self.sessions[session_id]["error"] = error
        
        self.sessions[session_id]["updated_at"] = datetime.utcnow()
        
        # Update database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        update_fields = ["status = ?"]
        params = [status]
        
        if progress is not None:
            update_fields.append("progress = ?")
            params.append(progress)
        
        if current_step is not None:
            update_fields.append("current_step = ?")
            params.append(current_step)
        
        if error is not None:
            update_fields.append("error = ?")
            params.append(error)
        
        update_fields.append("updated_at = CURRENT_TIMESTAMP")
        params.append(session_id)
        
        cursor.execute(f"""
            UPDATE sessions SET {', '.join(update_fields)}
            WHERE session_id = ?
        """, params)
        
        conn.commit()
        conn.close()
        
        logger.info(f"Updated session {session_id}: {status}")
    
    async def delete_session(self, session_id: str):
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
        
        # Remove from database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Deleted session: {session_id}")
    
    async def list_sessions(self) -> List[Dict[str, Any]]:
        """List all sessions"""
        return list(self.sessions.values())
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check for session manager"""
        return {
            "status": "healthy",
            "active_sessions": len(self.sessions),
            "database_connected": True
        }
