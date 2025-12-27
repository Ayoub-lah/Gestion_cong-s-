"""
Module de gestion de la base de données SQLite
"""
import sqlite3
from contextlib import contextmanager

class DatabaseManager:
    """Classe singleton pour gérer la connexion à la base de données"""
    
    _instance = None
    _db_path = "conges.db"
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_database()
        return cls._instance
    
    def _init_database(self):
        """Initialise la base de données avec les tables nécessaires"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Table des employés
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricule TEXT UNIQUE NOT NULL,
                    nom TEXT NOT NULL,
                    prenom TEXT NOT NULL,
                    service TEXT,
                    solde_conges INTEGER NOT NULL,
                    CHECK (solde_conges >= 0)
                )
            """)
            
            # Table des demandes de congé
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS demandes_conge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employe_id INTEGER NOT NULL,
                    date_debut TEXT NOT NULL,
                    date_fin TEXT NOT NULL,
                    type_conge TEXT NOT NULL,
                    statut TEXT NOT NULL DEFAULT 'En attente',
                    commentaire TEXT,
                    FOREIGN KEY (employe_id) REFERENCES employes(id),
                    CHECK (date_debut <= date_fin),
                    CHECK (statut IN ('En attente', 'Accepté', 'Refusé')),
                    CHECK (type_conge IN ('Annuel', 'Exceptionnel', 'Maladie', 'Sans solde'))
                )
            """)
            
            # Table des responsables (optionnel)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS responsables (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prenom TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    service TEXT NOT NULL
                )
            """)
            
            conn.commit()
    
    @contextmanager
    def get_connection(self):
        """Context manager pour gérer les connexions à la base"""
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    @classmethod
    def set_database_path(cls, path):
        """Permet de changer le chemin de la base de données (utile pour les tests)"""
        cls._db_path = path
        cls._instance = None  # Force la réinitialisation