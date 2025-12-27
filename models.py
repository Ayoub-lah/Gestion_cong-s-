"""
Classes métier du système de gestion des congés
"""
from abc import ABC, abstractmethod
from datetime import datetime, date

class Personne(ABC):
    """Classe abstraite représentant une personne"""
    
    def __init__(self, id_personne, nom, prenom):
        self._id = id_personne
        self._nom = nom
        self._prenom = prenom
    
    @property
    def id(self):
        return self._id
    
    @property
    def nom(self):
        return self._nom
    
    @property
    def prenom(self):
        return self._prenom
    
    @abstractmethod
    def afficher_infos(self):
        """Méthode abstraite pour afficher les informations"""
        pass
    
    def __str__(self):
        return f"{self._prenom} {self._nom}"


class Employe(Personne):
    """Classe représentant un employé"""
    
    def __init__(self, id_employe, matricule, nom, prenom, service, solde_conges):
        super().__init__(id_employe, nom, prenom)
        self._matricule = matricule
        self._service = service
        self._solde_conges = solde_conges
        self._demandes = []
    
    @property
    def matricule(self):
        return self._matricule
    
    @property
    def service(self):
        return self._service
    
    @property
    def solde_conges(self):
        return self._solde_conges
    
    @solde_conges.setter
    def solde_conges(self, valeur):
        """Setter avec validation pour éviter les soldes négatifs"""
        if valeur < 0:
            raise ValueError("Le solde de congés ne peut pas être négatif")
        self._solde_conges = valeur
    
    def consommer_conges(self, jours):
        """Consomme des jours de congé avec validation"""
        if jours < 0:
            raise ValueError("Le nombre de jours doit être positif")
        
        nouveau_solde = self._solde_conges - jours
        if nouveau_solde < 0:
            raise ValueError(f"Solde insuffisant. Solde actuel: {self._solde_conges}, requis: {jours}")
        
        self._solde_conges = nouveau_solde
        return True
    
    def ajouter_conges(self, jours):
        """Ajoute des jours de congé"""
        if jours < 0:
            raise ValueError("Le nombre de jours doit être positif")
        self._solde_conges += jours
    
    def ajouter_demande(self, demande):
        """Ajoute une demande à l'historique de l'employé"""
        self._demandes.append(demande)
    
    def afficher_infos(self):
        """Implémentation de la méthode abstraite"""
        return f"Employé {self._matricule}: {self._prenom} {self._nom} - Service: {self._service} - Solde: {self._solde_conges} jours"
    
    def get_demandes(self):
        """Retourne les demandes de l'employé"""
        return self._demandes.copy()


class Responsable(Personne):
    """Classe représentant un responsable RH"""
    
    def __init__(self, id_responsable, nom, prenom, email, service):
        super().__init__(id_responsable, nom, prenom)
        self._email = email
        self._service = service
    
    @property
    def email(self):
        return self._email
    
    @property
    def service(self):
        return self._service
    
    def afficher_infos(self):
        """Implémentation de la méthode abstraite"""
        return f"Responsable: {self._prenom} {self._nom} - Email: {self._email} - Service: {self._service}"
    
    def valider_demande(self, demande, commentaire="", acceptee=True):
        """Valide ou refuse une demande de congé"""
        if acceptee:
            demande.valider(commentaire, self)
        else:
            demande.refuser(commentaire, self)
        return demande


class DemandeConge(ABC):
    """Classe abstraite représentant une demande de congé"""
    
    def __init__(self, id_demande, employe, date_debut, date_fin):
        self._id = id_demande
        self._employe = employe
        self._date_debut = self._valider_date(date_debut)
        self._date_fin = self._valider_date(date_fin)
        self._valider_periode(date_debut, date_fin)
        self._statut = "En attente"
        self._commentaire = ""
        self._responsable_traitement = None
    
    @staticmethod
    def _valider_date(date_str):
        """Valide et convertit une date au format ISO"""
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"Date invalide: {date_str}. Format attendu: YYYY-MM-DD")
    
    @staticmethod
    def _valider_periode(date_debut, date_fin):
        """Valide que la date de fin est après la date de début"""
        debut = datetime.strptime(date_debut, "%Y-%m-%d").date()
        fin = datetime.strptime(date_fin, "%Y-%m-%d").date()
        
        if fin < debut:
            raise ValueError("La date de fin doit être postérieure à la date de début")
    
    @property
    def id(self):
        return self._id
    
    @property
    def employe(self):
        return self._employe
    
    @property
    def date_debut(self):
        return self._date_debut
    
    @property
    def date_fin(self):
        return self._date_fin
    
    @property
    def statut(self):
        return self._statut
    
    @property
    def commentaire(self):
        return self._commentaire
    
    @abstractmethod
    def get_type_conge(self):
        """Retourne le type de congé (méthode abstraite)"""
        pass
    
    @abstractmethod
    def calculer_jours(self):
        """Calcule le nombre de jours de la demande (méthode abstraite)"""
        pass
    
    def valider(self, commentaire="", responsable=None):
        """Valide la demande"""
        self._statut = "Accepté"
        self._commentaire = commentaire
        self._responsable_traitement = responsable
    
    def refuser(self, commentaire="", responsable=None):
        """Refuse la demande"""
        self._statut = "Refusé"
        self._commentaire = commentaire
        self._responsable_traitement = responsable
    
    def est_en_attente(self):
        """Vérifie si la demande est en attente"""
        return self._statut == "En attente"
    
    def __str__(self):
        return f"Demande #{self._id}: {self.get_type_conge()} du {self._date_debut} au {self._date_fin} - Statut: {self._statut}"


class CongeAnnuel(DemandeConge):
    """Congé annuel classique"""
    
    def __init__(self, id_demande, employe, date_debut, date_fin):
        super().__init__(id_demande, employe, date_debut, date_fin)
    
    def get_type_conge(self):
        return "Annuel"
    
    def calculer_jours(self):
        """Calcule le nombre de jours de congé (weekends exclus)"""
        jours = 0
        current_date = self._date_debut
        
        while current_date <= self._date_fin:
            # Exclure les weekends (samedi=5, dimanche=6)
            if current_date.weekday() < 5:
                jours += 1
            current_date = date.fromordinal(current_date.toordinal() + 1)
        
        return jours


class CongeExceptionnel(DemandeConge):
    """Congé exceptionnel (mariage, naissance, etc.)"""
    
    def __init__(self, id_demande, employe, date_debut, date_fin, raison):
        super().__init__(id_demande, employe, date_debut, date_fin)
        self._raison = raison
    
    def get_type_conge(self):
        return "Exceptionnel"
    
    def calculer_jours(self):
        """Les congés exceptionnels sont généralement limités à quelques jours"""
        jours = super().calculer_jours()
        # Limite à 5 jours maximum pour les congés exceptionnels
        return min(jours, 5)
    
    def get_raison(self):
        return self._raison
    
    def __str__(self):
        return f"{super().__str__()} - Raison: {self._raison}"


class CongeMaladie(DemandeConge):
    """Congé maladie"""
    
    def __init__(self, id_demande, employe, date_debut, date_fin, avec_certificat=False):
        super().__init__(id_demande, employe, date_debut, date_fin)
        self._avec_certificat = avec_certificat
    
    def get_type_conge(self):
        return "Maladie"
    
    def calculer_jours(self):
        """Les congés maladie ne consomment pas le solde normal"""
        return 0
    
    def necessite_certificat(self):
        return self._avec_certificat
    
    def __str__(self):
        certificat = " (avec certificat)" if self._avec_certificat else ""
        return f"{super().__str__()}{certificat}"


class CongeSansSolde(DemandeConge):
    """Congé sans solde"""
    
    def __init__(self, id_demande, employe, date_debut, date_fin):
        super().__init__(id_demande, employe, date_debut, date_fin)
    
    def get_type_conge(self):
        return "Sans solde"
    
    def calculer_jours(self):
        """Les congés sans solde ne consomment pas le solde"""
        return 0