# -*- coding: utf-8 -*-
"""
Alfred Nexus - Memory & Vector Engine
Implements Dual Storage Memory:
- relational logs & transcripts with SQLite3
- document indexing & similarity retrieval via built-in semantic Vector Storage or ChromaDB.
"""

import os
import sqlo_lite_mock_or_real as sqlite3 # Use Standard SQLite
import sqlite3
import json
import math
import re
from typing import List, Dict, Any, Tuple

# ========================================================
# PURE PYTHON SEMANTIC VECTOR SEARCH (Ultra-Compatible)
# ========================================================

class TinyVectorDB:
    """
    Safely indexes documents and searches them using TF-IDF and Cosine Similarity.
    Ensures 100% free offline operation with no external binary requirements.
    Can export/import states to local json files.
    """
    def __init__(self, storage_path: str = "nexus_vector_memory.json"):
        self.storage_path = storage_path
        self.documents: List[Dict[str, Any]] = []
        self.load_state()

    def clean_text(self, text: str) -> List[str]:
        words = re.findall(r"\w+", text.lower())
        stopwords = {"o", "a", "os", "as", "um", "uma", "de", "do", "da", "em", "para", "com", "e", "que", "se", "por", "ao", "aos", "no", "na"}
        return [w for w in words if w not in stopwords and len(w) > 2]

    def add_document(self, doc_id: str, content: str, metadata: Dict[str, Any] = None) -> None:
        self.documents.append({
            "id": doc_id,
            "content": content,
            "metadata": metadata or {},
            "tokens": self.clean_text(content)
        })
        self.save_state()

    def get_tf(self, tokens: List[str]) -> Dict[str, float]:
        tf = {}
        for token in tokens:
            tf[token] = tf.get(token, 0) + 1
        length = len(tokens) or 1
        return {k: v / length for k, v in tf.items()}

    def get_idf(self) -> Dict[str, float]:
        idf = {}
        total_docs = len(self.documents)
        for doc in self.documents:
            unique_tokens = set(doc["tokens"])
            for token in unique_tokens:
                idf[token] = idf.get(token, 0) + 1
        return {k: math.log(1 + total_docs / v) for k, v in idf.items()}

    def search(self, query: str, limit: int = 3) -> List[Tuple[Dict[str, Any], float]]:
        if not self.documents:
            return []
        
        query_tokens = self.clean_text(query)
        if not query_tokens:
            return [(d, 0.0) for d in self.documents[:limit]]

        idf = self.get_idf()
        query_tf = self.get_tf(query_tokens)
        
        # Calculate Query Vector magnitude
        query_vec = {k: v * idf.get(k, 0) for k, v in query_tf.items()}
        query_mag = math.sqrt(sum(v*v for v in query_vec.values())) or 1.0

        scores = []
        for doc in self.documents:
            doc_tokens = doc["tokens"]
            if not doc_tokens:
                scores.append((doc, 0.0))
                continue
                
            doc_tf = self.get_tf(doc_tokens)
            doc_vec = {k: v * idf.get(k, 0) for k, v in doc_tf.items()}
            doc_mag = math.sqrt(sum(v*v for v in doc_vec.values())) or 1.0

            # Cosine similarity dot product
            dot_product = sum(query_vec.get(k, 0) * doc_vec.get(k, 0) for k in query_vec)
            score = dot_product / (query_mag * doc_mag)
            scores.append((doc, score))

        # Sort by similarity score descending
        sorted_scores = sorted(scores, key=lambda x: x[1], reverse=True)
        return sorted_scores[:limit]

    def save_state(self) -> None:
        try:
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(self.documents, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def load_state(self) -> None:
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    self.documents = json.load(f)
            except Exception:
                self.documents = []


# ========================================================
# SQLITE RELATIONAL ENGINE (Agent Threads & History)
# ========================================================

class SQLiteMemoryDB:
    """
    Manages structured databases of conversation steps, full multi-agent logs,
    and summary checkpoints of long-term memory.
    """
    def __init__(self, db_path: str = "alfred_nexus_memory.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self) -> None:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        
        # Table of Conversations Sessions
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                title TEXT,
                summary TEXT
            )
        """)
        
        # Table of Multi-agent Execution Logs
        cur.execute("""
            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                agent_name TEXT,
                thought TEXT,
                action_taken TEXT,
                result TEXT,
                FOREIGN KEY(session_id) REFERENCES sessions(session_id)
            )
        """)
        
        # Table of Key Fact Summaries (RAG Cache)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS memory_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                summary_chunk TEXT,
                compiled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()

    def log_agent_step(self, session_id: str, agent_name: str, thought: str, action: str, result: str) -> None:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        
        # Create session if not exist
        cur.execute("INSERT OR IGNORE INTO sessions (session_id, title) VALUES (?, ?)", (session_id, "Sessão de Inovação Nexus"))
        
        cur.execute("""
            INSERT INTO agent_logs (session_id, agent_name, thought, action_taken, result)
            VALUES (?, ?, ?, ?, ?)
        """, (session_id, agent_name, thought, action, result))
        
        conn.commit()
        conn.close()

    def get_agent_logs(self, session_id: str) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM agent_logs WHERE session_id = ? ORDER BY id ASC", (session_id,))
        rows = cur.fetchall()
        
        logs = [dict(r) for r in rows]
        conn.close()
        return logs

    def save_summary(self, session_id: str, summary: str) -> None:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        
        cur.execute("INSERT OR IGNORE INTO sessions (session_id, title) VALUES (?, ?)", (session_id, "Sessão de Inovação Nexus"))
        cur.execute("UPDATE sessions SET summary = ? WHERE session_id = ?", (summary, session_id))
        
        cur.execute("""
            INSERT INTO memory_summaries (session_id, summary_chunk)
            VALUES (?, ?)
        """, (session_id, summary))
        
        conn.commit()
        conn.close()

    def get_latest_summary(self, session_id: str) -> str:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT summary_chunk FROM memory_summaries WHERE session_id = ? ORDER BY id DESC LIMIT 1", (session_id,))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else "Sem histórico prévio disponível."

    def list_sessions(self) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM sessions ORDER BY created_at DESC")
        rows = cur.fetchall()
        sessions = [dict(r) for r in rows]
        conn.close()
        return sessions


# ========================================================
# CONSOLIDATED MEMORY CONTROLLER
# ========================================================

class AlfredGlobalMemory:
    """
    Orchestrates relative and structured databases for user sessions.
    Simultaneously vectors memories and commits agent steps to SQLite.
    """
    def __init__(self):
        self.sql_db = SQLiteMemoryDB()
        self.vector_db = TinyVectorDB()

    def remember_context(self, query: str, session_id: str) -> str:
        """
        Gathers both sqlite summarized history and vector database search
        to formulate context injection.
        """
        # SQLite summary
        latest_summarized = self.sql_db.get_latest_summary(session_id)
        
        # Semantics vector search matches
        semantic_matches = self.vector_db.search(query, limit=3)
        context_lines = []
        
        if semantic_matches:
            context_lines.append("\n=== Encontros Semânticos Relevantes no RAG ===")
            for doc, score in semantic_matches:
                if score > 0.05: # Relevant threshold
                    context_lines.append(f"- [Score {score:.2f}] {doc['content']}")
                    
        return f"Histórico Resumido dos Agentes:\n{latest_summarized}\n" + "\n".join(context_lines)

    def learn_fact(self, session_id: str, text: str, meta: Dict[str, Any] = None) -> None:
        """
        Saves a distinct fact to the Vector database.
        """
        doc_id = f"fact_{session_id}_{len(self.vector_db.documents)}"
        self.vector_db.add_document(doc_id, text, meta)
