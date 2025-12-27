"""
Couche d'accès aux données (DAO)
"""
from datetime import datetime
from database import DatabaseManager
from models import Employe, Responsable, CongeAnnuel, CongeExceptionnel, CongeMaladie, CongeSansSolde

class EmployeDAO:
    """DAO pour la gestion des employés"""
    
    @staticmethod
    def create(employe):
        """Crée un nouvel employé en base"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO employes (matricule, nom, prenom, service, solde_conges)
                VALUES (?, ?, ?, ?, ?)
                """,
                (employe.matricule, employe.nom, employe.prenom, 
                 employe.service, employe.solde_conges)
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def find_by_id(employe_id):
        """Recherche un employé par son ID"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employes WHERE id = ?", (employe_id,))
            row = cursor.fetchone()
            if row:
                return EmployeDAO._row_to_employe(row)
        return None
    
    @staticmethod
    def find_by_matricule(matricule):
        """Recherche un employé par son matricule"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employes WHERE matricule = ?", (matricule,))
            row = cursor.fetchone()
            if row:
                return EmployeDAO._row_to_employe(row)
        return None
    
    @staticmethod
    def find_all():
        """Retourne tous les employés"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employes ORDER BY nom, prenom")
            return [EmployeDAO._row_to_employe(row) for row in cursor.fetchall()]
    
    @staticmethod
    def update_solde(employe_id, nouveau_solde):
        """Met à jour le solde de congés d'un employé"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE employes SET solde_conges = ? WHERE id = ?",
                (nouveau_solde, employe_id)
            )
            conn.commit()
            return cursor.rowcount > 0
    
    @staticmethod
    def _row_to_employe(row):
        """Convertit une ligne SQL en objet Employe"""
        return Employe(
            row['id'],
            row['matricule'],
            row['nom'],
            row['prenom'],
            row['service'],
            row['solde_conges']
        )


class DemandeCongeDAO:
    """DAO pour la gestion des demandes de congé"""
    
    @staticmethod
    def create(demande):
        """Crée une nouvelle demande de congé"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO demandes_conge 
                (employe_id, date_debut, date_fin, type_conge, statut, commentaire)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    demande.employe.id,
                    demande.date_debut.isoformat(),
                    demande.date_fin.isoformat(),
                    demande.get_type_conge(),
                    demande.statut,
                    demande.commentaire
                )
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def find_by_id(demande_id):
        """Recherche une demande par son ID"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT d.*, e.matricule, e.nom, e.prenom, e.service, e.solde_conges
                FROM demandes_conge d
                JOIN employes e ON d.employe_id = e.id
                WHERE d.id = ?
                """,
                (demande_id,)
            )
            row = cursor.fetchone()
            if row:
                return DemandeCongeDAO._row_to_demande(row)
        return None
    
    @staticmethod
    def find_by_employe(employe_id):
        """Retourne toutes les demandes d'un employé"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT d.*, e.matricule, e.nom, e.prenom, e.service, e.solde_conges
                FROM demandes_conge d
                JOIN employes e ON d.employe_id = e.id
                WHERE d.employe_id = ?
                ORDER BY d.date_debut DESC
                """,
                (employe_id,)
            )
            return [DemandeCongeDAO._row_to_demande(row) for row in cursor.fetchall()]
    
    @staticmethod
    def find_by_statut(statut):
        """Retourne toutes les demandes avec un statut donné"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT d.*, e.matricule, e.nom, e.prenom, e.service, e.solde_conges
                FROM demandes_conge d
                JOIN employes e ON d.employe_id = e.id
                WHERE d.statut = ?
                ORDER BY d.date_debut DESC
                """,
                (statut,)
            )
            return [DemandeCongeDAO._row_to_demande(row) for row in cursor.fetchall()]
    
    @staticmethod
    def find_all():
        """Retourne toutes les demandes"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT d.*, e.matricule, e.nom, e.prenom, e.service, e.solde_conges
                FROM demandes_conge d
                JOIN employes e ON d.employe_id = e.id
                ORDER BY d.date_debut DESC
                """
            )
            return [DemandeCongeDAO._row_to_demande(row) for row in cursor.fetchall()]
    
    @staticmethod
    def update_statut(demande_id, nouveau_statut, commentaire=""):
        """Met à jour le statut d'une demande"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE demandes_conge 
                SET statut = ?, commentaire = ?
                WHERE id = ?
                """,
                (nouveau_statut, commentaire, demande_id)
            )
            conn.commit()
            return cursor.rowcount > 0
    
    @staticmethod
    def _row_to_demande(row):
        """Convertit une ligne SQL en objet DemandeConge approprié"""
        employe = Employe(
            row['employe_id'],
            row['matricule'],
            row['nom'],
            row['prenom'],
            row['service'],
            row['solde_conges']
        )
        
        type_conge = row['type_conge']
        
        if type_conge == "Annuel":
            demande = CongeAnnuel(
                row['id'],
                employe,
                row['date_debut'],
                row['date_fin']
            )
        elif type_conge == "Exceptionnel":
            demande = CongeExceptionnel(
                row['id'],
                employe,
                row['date_debut'],
                row['date_fin'],
                "Non spécifiée"
            )
        elif type_conge == "Maladie":
            demande = CongeMaladie(
                row['id'],
                employe,
                row['date_debut'],
                row['date_fin'],
                False
            )
        elif type_conge == "Sans solde":
            demande = CongeSansSolde(
                row['id'],
                employe,
                row['date_debut'],
                row['date_fin']
            )
        else:
            raise ValueError(f"Type de congé inconnu: {type_conge}")
        
        # Mettre à jour le statut et le commentaire
        if row['statut'] == "Accepté":
            demande.valider(row.get('commentaire', ''))
        elif row['statut'] == "Refusé":
            demande.refuser(row.get('commentaire', ''))
        
        return demande


class ResponsableDAO:
    """DAO pour la gestion des responsables"""
    
    @staticmethod
    def create(responsable):
        """Crée un nouveau responsable"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO responsables (nom, prenom, email, service)
                VALUES (?, ?, ?, ?)
                """,
                (responsable.nom, responsable.prenom, responsable.email, responsable.service)
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def find_by_email(email):
        """Recherche un responsable par email"""
        with DatabaseManager().get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM responsables WHERE email = ?", (email,))
            row = cursor.fetchone()
            if row:
                return Responsable(
                    row['id'],
                    row['nom'],
                    row['prenom'],
                    row['email'],
                    row['service']
                )
        return None