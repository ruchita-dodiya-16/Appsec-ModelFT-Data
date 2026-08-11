import logging
from typing import Dict, Optional
import time
import hashlib
import sqlite3
from token_generation_service import token_service

class TraderAuthenticationManager:
    def __init__(self, db_path: str = 'trader_database.sqlite'):






        self._db_path = db_path
        self._setup_database()
        self.logger = logging.getLogger('TraderAuthenticationManager')
        self.logger.setLevel(logging.INFO)
    
    def _setup_database(self):



        with sqlite3.connect(self._db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS traders (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    api_access_level INTEGER DEFAULT 0,
                    last_login REAL DEFAULT 0
                )































                    INSERT INTO traders 
                    (username, password_hash, salt, api_access_level) 
                    VALUES (?, ?, ?, ?)