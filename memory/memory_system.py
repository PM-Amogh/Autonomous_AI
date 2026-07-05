"""
MEMORY SYSTEM - Persistent storage with vector search
Stores all conversations, context, and enables semantic search
"""

import sqlite3
import json
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from datetime import datetime
from typing import List, Dict, Optional
import logging
from pathlib import Path
from config import Config

logger = logging.getLogger(__name__)

class MemorySystem:
    def __init__(self):
        self.db_path = Config.MEMORY_DB
        self.vector_db_path = Config.VECTOR_DB
        self.embedding_model = None
        self.chroma_client = None
        self.collection = None
        self.initialize()
    
    def initialize(self):
        """Initialize memory databases"""
        # SQLite for structured data
        self._init_sqlite()
        
        # ChromaDB for vector search
        self._init_vector_db()
        
        # Load embedding model
        self._load_embedding_model()
    
    def _init_sqlite(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_input TEXT NOT NULL,
                ai_response TEXT NOT NULL,
                device TEXT,
                location TEXT,
                context TEXT,
                intent TEXT
            )
        """)
        
        # Facts table (learned information)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                category TEXT,
                fact TEXT NOT NULL,
                source TEXT,
                confidence REAL DEFAULT 1.0
            )
        """)
        
        # User preferences
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        
        # Tasks and goals
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                priority INTEGER DEFAULT 0,
                deadline TEXT,
                completed TEXT,
                result TEXT
            )
        """)
        
        # Projects tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                path TEXT NOT NULL,
                language TEXT,
                last_accessed TEXT,
                status TEXT,
                description TEXT,
                files_count INTEGER,
                lines_of_code INTEGER
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info("SQLite database initialized")
    
    def _init_vector_db(self):
        """Initialize ChromaDB for vector search"""
        self.chroma_client = chromadb.PersistentClient(
            path=str(self.vector_db_path),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="memory",
            metadata={"description": "AI assistant memory store"}
        )
        
        logger.info("ChromaDB initialized")
    
    def _load_embedding_model(self):
        """Load sentence transformer for embeddings"""
        logger.info(f"Loading embedding model: {Config.EMBEDDING_MODEL}")
        self.embedding_model = SentenceTransformer(
            Config.EMBEDDING_MODEL,
            cache_folder=Config.MODELS_DIR
        )
        logger.info("Embedding model loaded")
    
    def store_conversation(
        self,
        user_input: str,
        ai_response: str,
        device: str = None,
        location: str = None,
        context: Dict = None,
        intent: Dict = None
    ):
        """Store conversation in memory"""
        timestamp = datetime.now().isoformat()
        
        # Store in SQLite
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO conversations 
            (timestamp, user_input, ai_response, device, location, context, intent)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            user_input,
            ai_response,
            device,
            location,
            json.dumps(context) if context else None,
            json.dumps(intent) if intent else None
        ))
        
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Store in vector DB for semantic search
        combined_text = f"User: {user_input}\nAssistant: {ai_response}"
        embedding = self.embedding_model.encode(combined_text).tolist()
        
        self.collection.add(
            embeddings=[embedding],
            documents=[combined_text],
            metadatas=[{
                "timestamp": timestamp,
                "device": device or "unknown",
                "type": "conversation"
            }],
            ids=[f"conv_{conversation_id}"]
        )
        
        logger.debug(f"Stored conversation {conversation_id}")
    
    def search_memory(
        self,
        query: str,
        top_k: int = None,
        filter_device: str = None
    ) -> List[Dict]:
        """Search memory using semantic similarity"""
        top_k = top_k or Config.RAG_TOP_K
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Search vector DB
        where_filter = {}
        if filter_device:
            where_filter["device"] = filter_device
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter if where_filter else None
        )
        
        # Format results
        memories = []
        if results['documents'] and results['documents'][0]:
            for doc, metadata, distance in zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            ):
                memories.append({
                    "content": doc,
                    "metadata": metadata,
                    "relevance": 1 - distance  # Convert distance to similarity
                })
        
        return memories
    
    def store_fact(
        self,
        fact: str,
        category: str = None,
        source: str = None,
        confidence: float = 1.0
    ):
        """Store a learned fact"""
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO facts (timestamp, category, fact, source, confidence)
            VALUES (?, ?, ?, ?, ?)
        """, (timestamp, category, fact, source, confidence))
        
        fact_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Also store in vector DB
        embedding = self.embedding_model.encode(fact).tolist()
        self.collection.add(
            embeddings=[embedding],
            documents=[fact],
            metadatas=[{
                "timestamp": timestamp,
                "category": category or "general",
                "type": "fact"
            }],
            ids=[f"fact_{fact_id}"]
        )
    
    def get_preference(self, key: str) -> Optional[str]:
        """Get user preference"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT value FROM preferences WHERE key = ?", (key,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def set_preference(self, key: str, value: str):
        """Set user preference"""
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO preferences (key, value, timestamp)
            VALUES (?, ?, ?)
        """, (key, value, timestamp))
        
        conn.commit()
        conn.close()
    
    def create_task(
        self,
        description: str,
        priority: int = 0,
        deadline: str = None
    ) -> int:
        """Create a new task"""
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO tasks (created, description, priority, deadline)
            VALUES (?, ?, ?, ?)
        """, (timestamp, description, priority, deadline))
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return task_id
    
    def update_task(
        self,
        task_id: int,
        status: str = None,
        result: str = None
    ):
        """Update task status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        updates = []
        values = []
        
        if status:
            updates.append("status = ?")
            values.append(status)
            
            if status == "completed":
                updates.append("completed = ?")
                values.append(datetime.now().isoformat())
        
        if result:
            updates.append("result = ?")
            values.append(result)
        
        if updates:
            values.append(task_id)
            query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
        
        conn.close()
    
    def get_pending_tasks(self) -> List[Dict]:
        """Get all pending tasks"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, description, priority, deadline, created
            FROM tasks
            WHERE status = 'pending'
            ORDER BY priority DESC, created ASC
        """)
        
        tasks = []
        for row in cursor.fetchall():
            tasks.append({
                "id": row[0],
                "description": row[1],
                "priority": row[2],
                "deadline": row[3],
                "created": row[4]
            })
        
        conn.close()
        return tasks
    
    def track_project(
        self,
        name: str,
        path: str,
        language: str = None,
        description: str = None
    ):
        """Track a code project"""
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO projects
            (name, path, language, last_accessed, description, status)
            VALUES (?, ?, ?, ?, ?, 'active')
        """, (name, path, language, timestamp, description))
        
        conn.commit()
        conn.close()
    
    def get_recent_projects(self, limit: int = 10) -> List[Dict]:
        """Get recently accessed projects"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT name, path, language, last_accessed, status
            FROM projects
            ORDER BY last_accessed DESC
            LIMIT ?
        """, (limit,))
        
        projects = []
        for row in cursor.fetchall():
            projects.append({
                "name": row[0],
                "path": row[1],
                "language": row[2],
                "last_accessed": row[3],
                "status": row[4]
            })
        
        conn.close()
        return projects
    
    def get_conversation_history(
        self,
        limit: int = 20,
        device: str = None
    ) -> List[Dict]:
        """Get recent conversation history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if device:
            cursor.execute("""
                SELECT timestamp, user_input, ai_response, device
                FROM conversations
                WHERE device = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (device, limit))
        else:
            cursor.execute("""
                SELECT timestamp, user_input, ai_response, device
                FROM conversations
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
        
        history = []
        for row in cursor.fetchall():
            history.append({
                "timestamp": row[0],
                "user": row[1],
                "assistant": row[2],
                "device": row[3]
            })
        
        conn.close()
        return list(reversed(history))  # Chronological order
