"""
Services métier pour la gestion des congés
"""
from datetime import date
from models import Employe, Responsable, CongeAnnuel, CongeExceptionnel, CongeMaladie, CongeSansSolde
from daos import EmployeDAO, DemandeCongeDAO, ResponsableDAO

class GestionCongesService:
    """Service principal de gestion des congés"""
    
    def __init__(self):
        self._employes = {}
        self._demandes = {}
        self._responsables = {}
    
    # Gestion des employés
    
    def ajouter_employe(self, matricule, nom, prenom, service, solde_initial=22):
        """Ajoute un nouvel employé"""
        # Vérifier si le matricule existe déjà
        if EmployeDAO.find_by_matricule(matricule):
            raise ValueError(f"Un employé avec le matricule {matricule} existe déjà")
        
        # Créer l'objet Employe
        employe = Employe(None, matricule, nom, prenom, service, solde_initial)
        
        # Sauvegarder en base
        employe_id = EmployeDAO.create(employe)
        
        # Mettre à jour l'ID
        return EmployeDAO.find_by_id(employe_id)
    
    def get_employe(self, employe_id):
        """Récupère un employé par son ID"""
        return EmployeDAO.find_by_id(employe_id)
    
    def get_employe_par_matricule(self, matricule):
        """Récupère un employé par son matricule"""
        return EmployeDAO.find_by_matricule(matricule)
    
    def lister_employes(self):
        """Liste tous les employés"""
        return EmployeDAO.find_all()
    
    # Gestion des demandes de congé
    
    def creer_demande_conge(self, employe_id, type_conge, date_debut, date_fin, **kwargs):
        """Crée une nouvelle demande de congé"""
        # Récupérer l'employé
        employe = self.get_employe(employe_id)
        if not employe:
            raise ValueError(f"Employé #{employe_id} non trouvé")
        
        # Créer l'objet demande selon le type
        if type_conge == "Annuel":
            demande = CongeAnnuel(None, employe, date_debut, date_fin)
        elif type_conge == "Exceptionnel":
            raison = kwargs.get('raison', 'Non spécifiée')
            demande = CongeExceptionnel(None, employe, date_debut, date_fin, raison)
        elif type_conge == "Maladie":
            avec_certificat = kwargs.get('avec_certificat', False)
            demande = CongeMaladie(None, employe, date_debut, date_fin, avec_certificat)
        elif type_conge == "Sans solde":
            demande = CongeSansSolde(None, employe, date_debut, date_fin)
        else:
            raise ValueError(f"Type de congé non supporté: {type_conge}")
        
        # Vérifier le solde pour les congés annuels
        if type_conge == "Annuel":
            jours_demandes = demande.calculer_jours()
            try:
                employe.consommer_conges(jours_demandes)
            except ValueError as e:
                demande.refuser(f"Solde insuffisant: {str(e)}")
        
        # Sauvegarder en base
        demande_id = DemandeCongeDAO.create(demande)
        
        # Ajouter à l'employé
        demande_complete = DemandeCongeDAO.find_by_id(demande_id)
        employe.ajouter_demande(demande_complete)
        
        return demande_complete
    
    def traiter_demande(self, demande_id, decision, commentaire="", responsable=None):
        """Traite une demande de congé (acceptation ou refus)"""
        demande = DemandeCongeDAO.find_by_id(demande_id)
        if not demande:
            raise ValueError(f"Demande #{demande_id} non trouvée")
        
        if not demande.est_en_attente():
            raise ValueError(f"La demande #{demande_id} a déjà été traitée")
        
        if decision == "accepte":
            # Pour les congés annuels, vérifier à nouveau le solde
            if demande.get_type_conge() == "Annuel":
                jours = demande.calculer_jours()
                employe = demande.employe
                
                try:
                    employe.consommer_conges(jours)
                    # Mettre à jour en base
                    EmployeDAO.update_solde(employe.id, employe.solde_conges)
                    demande.valider(commentaire, responsable)
                except ValueError as e:
                    demande.refuser(f"Solde insuffisant lors du traitement: {str(e)}", responsable)
            else:
                demande.valider(commentaire, responsable)
        else:
            demande.refuser(commentaire, responsable)
        
        # Mettre à jour en base
        DemandeCongeDAO.update_statut(demande.id, demande.statut, demande.commentaire)
        
        return demande
    
    def get_demandes_en_attente(self):
        """Récupère toutes les demandes en attente"""
        return DemandeCongeDAO.find_by_statut("En attente")
    
    def get_demandes_par_employe(self, employe_id):
        """Récupère toutes les demandes d'un employé"""
        return DemandeCongeDAO.find_by_employe(employe_id)
    
    def get_demandes_acceptees(self):
        """Récupère toutes les demandes acceptées"""
        return DemandeCongeDAO.find_by_statut("Accepté")
    
    def get_demandes_refusees(self):
        """Récupère toutes les demandes refusées"""
        return DemandeCongeDAO.find_by_statut("Refusé")
    
    def get_toutes_demandes(self):
        """Récupère toutes les demandes"""
        return DemandeCongeDAO.find_all()
    
    # Gestion des responsables
    
    def ajouter_responsable(self, nom, prenom, email, service):
        """Ajoute un nouveau responsable"""
        if ResponsableDAO.find_by_email(email):
            raise ValueError(f"Un responsable avec l'email {email} existe déjà")
        
        responsable = Responsable(None, nom, prenom, email, service)
        responsable_id = ResponsableDAO.create(responsable)
        
        # Pour simplifier, on ne récupère pas l'objet complet
        return responsable
    
    def verifier_solde_employe(self, employe_id):
        """Vérifie le solde de congés d'un employé"""
        employe = self.get_employe(employe_id)
        if not employe:
            raise ValueError(f"Employé #{employe_id} non trouvé")
        
        # Calculer les jours déjà consommés (congés annuels acceptés)
        demandes = self.get_demandes_par_employe(employe_id)
        jours_consommes = sum(
            d.calculer_jours() for d in demandes 
            if d.get_type_conge() == "Annuel" and d.statut == "Accepté"
        )
        
        return {
            'employe': employe,
            'solde_initial': 22,  # Par défaut
            'solde_actuel': employe.solde_conges,
            'jours_consommes': jours_consommes,
            'jours_restants': employe.solde_conges
        }