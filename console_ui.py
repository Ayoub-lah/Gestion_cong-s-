"""
Interface utilisateur en mode console
"""
import sys
import os
from datetime import datetime
from services import GestionCongesService

class ConsoleUI:
    """Interface console pour le système de gestion des congés"""
    
    def __init__(self):
        self.service = GestionCongesService()
        self.current_user = None
    
    def clear_screen(self):
        """Efface l'écran"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def afficher_menu_principal(self):
        """Affiche le menu principal"""
        self.clear_screen()
        print("=" * 50)
        print("SYSTÈME DE GESTION DES CONGÉS")
        print("=" * 50)
        print("\nMenu principal:")
        print("1. Gestion des employés")
        print("2. Gestion des demandes de congé")
        print("3. Traitement des demandes (RH)")
        print("4. Consultation")
        print("5. Initialiser la base de données")
        print("0. Quitter")
    
    def afficher_menu_employes(self):
        """Affiche le menu de gestion des employés"""
        self.clear_screen()
        print("=" * 50)
        print("GESTION DES EMPLOYÉS")
        print("=" * 50)
        print("\n1. Ajouter un employé")
        print("2. Lister tous les employés")
        print("3. Consulter le solde d'un employé")
        print("4. Retour au menu principal")
    
    def afficher_menu_demandes(self):
        """Affiche le menu de gestion des demandes"""
        self.clear_screen()
        print("=" * 50)
        print("GESTION DES DEMANDES DE CONGÉ")
        print("=" * 50)
        print("\n1. Créer une nouvelle demande")
        print("2. Mes demandes (par matricule)")
        print("3. Retour au menu principal")
    
    def afficher_menu_traitement(self):
        """Affiche le menu de traitement RH"""
        self.clear_screen()
        print("=" * 50)
        print("TRAITEMENT DES DEMANDES (RH)")
        print("=" * 50)
        print("\n1. Voir les demandes en attente")
        print("2. Traiter une demande")
        print("3. Voir toutes les demandes")
        print("4. Retour au menu principal")
    
    def afficher_menu_consultation(self):
        """Affiche le menu de consultation"""
        self.clear_screen()
        print("=" * 50)
        print("CONSULTATION")
        print("=" * 50)
        print("\n1. Voir tous les employés avec leur solde")
        print("2. Voir les demandes acceptées")
        print("3. Voir les demandes refusées")
        print("4. Retour au menu principal")
    
    def saisir_employe(self):
        """Saisie des informations d'un employé"""
        print("\n--- Ajout d'un nouvel employé ---")
        
        matricule = input("Matricule: ").strip()
        if not matricule:
            print("Erreur: Le matricule est obligatoire")
            return
        
        nom = input("Nom: ").strip()
        if not nom:
            print("Erreur: Le nom est obligatoire")
            return
        
        prenom = input("Prénom: ").strip()
        if not prenom:
            print("Erreur: Le prénom est obligatoire")
            return
        
        service = input("Service: ").strip()
        solde = input("Solde initial (défaut: 22): ").strip()
        solde = int(solde) if solde.isdigit() else 22
        
        try:
            employe = self.service.ajouter_employe(matricule, nom, prenom, service, solde)
            print(f"\n✅ Employé ajouté avec succès: {employe.prenom} {employe.nom}")
        except ValueError as e:
            print(f"\n❌ Erreur: {e}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def lister_employes(self):
        """Liste tous les employés"""
        print("\n--- Liste des employés ---")
        
        employes = self.service.lister_employes()
        if not employes:
            print("Aucun employé enregistré")
        else:
            for i, employe in enumerate(employes, 1):
                print(f"{i}. {employe.matricule} - {employe.prenom} {employe.nom} - "
                      f"{employe.service} - Solde: {employe.solde_conges} jours")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def consulter_solde(self):
        """Consulte le solde d'un employé"""
        print("\n--- Consultation du solde ---")
        
        matricule = input("Matricule de l'employé: ").strip()
        employe = self.service.get_employe_par_matricule(matricule)
        
        if not employe:
            print(f"❌ Aucun employé trouvé avec le matricule {matricule}")
        else:
            info_solde = self.service.verifier_solde_employe(employe.id)
            print(f"\nEmployé: {employe.prenom} {employe.nom}")
            print(f"Service: {employe.service}")
            print(f"Solde actuel: {info_solde['solde_actuel']} jours")
            print(f"Jours consommés: {info_solde['jours_consommes']} jours")
            print(f"Jours restants: {info_solde['jours_restants']} jours")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def creer_demande(self):
        """Crée une nouvelle demande de congé"""
        print("\n--- Nouvelle demande de congé ---")
        
        # Recherche de l'employé
        matricule = input("Matricule de l'employé: ").strip()
        employe = self.service.get_employe_par_matricule(matricule)
        
        if not employe:
            print(f"❌ Aucun employé trouvé avec le matricule {matricule}")
            input("\nAppuyez sur Entrée pour continuer...")
            return
        
        # Type de congé
        print("\nTypes de congé disponibles:")
        print("1. Annuel")
        print("2. Exceptionnel (mariage, naissance, etc.)")
        print("3. Maladie")
        print("4. Sans solde")
        
        choix_type = input("\nChoisissez le type de congé (1-4): ").strip()
        type_conge_map = {
            '1': 'Annuel',
            '2': 'Exceptionnel',
            '3': 'Maladie',
            '4': 'Sans solde'
        }
        
        if choix_type not in type_conge_map:
            print("❌ Choix invalide")
            input("\nAppuyez sur Entrée pour continuer...")
            return
        
        type_conge = type_conge_map[choix_type]
        
        # Dates
        date_debut = input("Date de début (YYYY-MM-DD): ").strip()
        date_fin = input("Date de fin (YYYY-MM-DD): ").strip()
        
        # Informations supplémentaires selon le type
        kwargs = {}
        if type_conge == "Exceptionnel":
            raison = input("Raison du congé exceptionnel: ").strip()
            kwargs['raison'] = raison
        elif type_conge == "Maladie":
            certificat = input("Avec certificat médical? (o/n): ").strip().lower()
            kwargs['avec_certificat'] = (certificat == 'o')
        
        try:
            demande = self.service.creer_demande_conge(
                employe.id, type_conge, date_debut, date_fin, **kwargs
            )
            print(f"\n✅ Demande créée avec succès!")
            print(f"   Référence: #{demande.id}")
            print(f"   Statut: {demande.statut}")
            
            if demande.statut == "Refusé":
                print(f"   Raison: {demande.commentaire}")
        except ValueError as e:
            print(f"\n❌ Erreur: {e}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def voir_mes_demandes(self):
        """Affiche les demandes d'un employé"""
        print("\n--- Mes demandes de congé ---")
        
        matricule = input("Votre matricule: ").strip()
        employe = self.service.get_employe_par_matricule(matricule)
        
        if not employe:
            print(f"❌ Aucun employé trouvé avec le matricule {matricule}")
        else:
            demandes = self.service.get_demandes_par_employe(employe.id)
            
            if not demandes:
                print("Aucune demande de congé trouvée")
            else:
                print(f"\nDemandes de {employe.prenom} {employe.nom}:")
                for demande in demandes:
                    statut_symbol = "⏳" if demande.est_en_attente() else "✅" if demande.statut == "Accepté" else "❌"
                    print(f"{statut_symbol} {demande}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def voir_demandes_en_attente(self):
        """Affiche les demandes en attente de traitement"""
        print("\n--- Demandes en attente ---")
        
        demandes = self.service.get_demandes_en_attente()
        
        if not demandes:
            print("Aucune demande en attente")
        else:
            for demande in demandes:
                employe = demande.employe
                print(f"\n📋 Demande #{demande.id}")
                print(f"   Employé: {employe.prenom} {employe.nom} ({employe.matricule})")
                print(f"   Type: {demande.get_type_conge()}")
                print(f"   Période: {demande.date_debut} au {demande.date_fin}")
                print(f"   Jours demandés: {demande.calculer_jours()}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def traiter_demande(self):
        """Traite une demande de congé"""
        print("\n--- Traitement d'une demande ---")
        
        try:
            demande_id = int(input("ID de la demande à traiter: ").strip())
        except ValueError:
            print("❌ ID invalide")
            input("\nAppuyez sur Entrée pour continuer...")
            return
        
        # Chercher la demande parmi celles en attente
        demandes_attente = self.service.get_demandes_en_attente()
        demande_obj = None
        for d in demandes_attente:
            if d.id == demande_id:
                demande_obj = d
                break
        
        if not demande_obj:
            print(f"❌ Aucune demande en attente avec l'ID {demande_id}")
            input("\nAppuyez sur Entrée pour continuer...")
            return
        
        print(f"\nDétails de la demande #{demande_id}:")
        print(f"   Employé: {demande_obj.employe.prenom} {demande_obj.employe.nom}")
        print(f"   Type: {demande_obj.get_type_conge()}")
        print(f"   Période: {demande_obj.date_debut} au {demande_obj.date_fin}")
        print(f"   Jours demandés: {demande_obj.calculer_jours()}")
        print(f"   Solde actuel de l'employé: {demande_obj.employe.solde_conges} jours")
        
        print("\nDécision:")
        print("1. Accepter la demande")
        print("2. Refuser la demande")
        
        choix = input("\nVotre choix (1-2): ").strip()
        if choix not in ['1', '2']:
            print("❌ Choix invalide")
            input("\nAppuyez sur Entrée pour continuer...")
            return
        
        commentaire = input("Commentaire (optionnel): ").strip()
        
        try:
            if choix == '1':
                demande_traitee = self.service.traiter_demande(
                    demande_id, "accepte", commentaire
                )
                print(f"\n✅ Demande #{demande_id} acceptée!")
            else:
                demande_traitee = self.service.traiter_demande(
                    demande_id, "refuse", commentaire
                )
                print(f"\n❌ Demande #{demande_id} refusée!")
            
            print(f"   Nouveau statut: {demande_traitee.statut}")
            if demande_traitee.commentaire:
                print(f"   Commentaire: {demande_traitee.commentaire}")
            
            # Afficher le nouveau solde si c'était un congé annuel
            if demande_traitee.get_type_conge() == "Annuel" and demande_traitee.statut == "Accepté":
                employe = demande_traitee.employe
                print(f"   Nouveau solde de {employe.prenom} {employe.nom}: {employe.solde_conges} jours")
                
        except ValueError as e:
            print(f"\n❌ Erreur lors du traitement: {e}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def voir_toutes_demandes(self):
        """Affiche toutes les demandes"""
        print("\n--- Toutes les demandes ---")
        
        demandes = self.service.get_toutes_demandes()
        
        if not demandes:
            print("Aucune demande trouvée")
        else:
            for demande in demandes:
                statut_symbol = "⏳" if demande.est_en_attente() else "✅" if demande.statut == "Accepté" else "❌"
                employe = demande.employe
                print(f"\n{statut_symbol} Demande #{demande.id}")
                print(f"   Employé: {employe.prenom} {employe.nom} ({employe.matricule})")
                print(f"   Type: {demande.get_type_conge()}")
                print(f"   Période: {demande.date_debut} au {demande.date_fin}")
                print(f"   Statut: {demande.statut}")
                if demande.commentaire:
                    print(f"   Commentaire: {demande.commentaire}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def voir_demandes_acceptees(self):
        """Affiche les demandes acceptées"""
        print("\n--- Demandes acceptées ---")
        
        demandes = self.service.get_demandes_acceptees()
        
        if not demandes:
            print("Aucune demande acceptée")
        else:
            for demande in demandes:
                employe = demande.employe
                print(f"\n✅ {demande}")
                print(f"   Employé: {employe.prenom} {employe.nom}")
                print(f"   Jours: {demande.calculer_jours()}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def voir_demandes_refusees(self):
        """Affiche les demandes refusées"""
        print("\n--- Demandes refusées ---")
        
        demandes = self.service.get_demandes_refusees()
        
        if not demandes:
            print("Aucune demande refusée")
        else:
            for demande in demandes:
                employe = demande.employe
                print(f"\n❌ {demande}")
                print(f"   Employé: {employe.prenom} {employe.nom}")
                if demande.commentaire:
                    print(f"   Raison: {demande.commentaire}")
        
        input("\nAppuyez sur Entrée pour continuer...")
    
    def initialiser_base(self):
        """Initialise la base de données avec des données de test"""
        from database import DatabaseManager
        
        print("\n--- Initialisation de la base de données ---")
        
        confirmation = input("Cela va recréer toutes les tables. Continuer? (o/n): ").strip().lower()
        if confirmation != 'o':
            print("Annulé")
            input("\nAppuyez sur Entrée pour continuer...")
            return
        
        # Réinitialiser la base
        DatabaseManager._instance = None
        db = DatabaseManager()
        
        print("\n✅ Base de données initialisée avec succès!")
        print("\nCréation de données de test...")
        
        # Créer quelques employés de test
        employes_test = [
            ("E001", "Dupont", "Alice", "Informatique", 22),
            ("E002", "Martin", "Bob", "Comptabilité", 25),
            ("E003", "Durand", "Claire", "RH", 22),
            ("E004", "Leroy", "David", "Informatique", 20),
            ("E005", "Moreau", "Eva", "Marketing", 22),
        ]
        
        for emp in employes_test:
            try:
                self.service.ajouter_employe(*emp)
                print(f"   Employé créé: {emp[2]} {emp[1]} ({emp[0]})")
            except ValueError as e:
                print(f"   Erreur pour {emp[0]}: {e}")
        
        # Créer un responsable
        try:
            self.service.ajouter_responsable("Admin", "System", "admin@entreprise.com", "RH")
            print("   Responsable RH créé")
        except ValueError as e:
            print(f"   Erreur pour le responsable: {e}")
        
        print("\n✅ Données de test créées avec succès!")
        input("\nAppuyez sur Entrée pour continuer...")
    
    def run(self):
        """Lance l'interface console"""
        while True:
            self.afficher_menu_principal()
            choix = input("\nVotre choix (0-5): ").strip()
            
            if choix == '0':
                print("\nAu revoir!")
                sys.exit(0)
            
            elif choix == '1':
                self.gestion_employes()
            
            elif choix == '2':
                self.gestion_demandes()
            
            elif choix == '3':
                self.traitement_demandes()
            
            elif choix == '4':
                self.consultation()
            
            elif choix == '5':
                self.initialiser_base()
            
            else:
                print("❌ Choix invalide!")
                input("\nAppuyez sur Entrée pour continuer...")
    
    def gestion_employes(self):
        """Gère le sous-menu employés"""
        while True:
            self.afficher_menu_employes()
            choix = input("\nVotre choix (1-4): ").strip()
            
            if choix == '1':
                self.saisir_employe()
            elif choix == '2':
                self.lister_employes()
            elif choix == '3':
                self.consulter_solde()
            elif choix == '4':
                break
            else:
                print("❌ Choix invalide!")
                input("\nAppuyez sur Entrée pour continuer...")
    
    def gestion_demandes(self):
        """Gère le sous-menu demandes"""
        while True:
            self.afficher_menu_demandes()
            choix = input("\nVotre choix (1-3): ").strip()
            
            if choix == '1':
                self.creer_demande()
            elif choix == '2':
                self.voir_mes_demandes()
            elif choix == '3':
                break
            else:
                print("❌ Choix invalide!")
                input("\nAppuyez sur Entrée pour continuer...")
    
    def traitement_demandes(self):
        """Gère le sous-menu traitement RH"""
        while True:
            self.afficher_menu_traitement()
            choix = input("\nVotre choix (1-4): ").strip()
            
            if choix == '1':
                self.voir_demandes_en_attente()
            elif choix == '2':
                self.traiter_demande()
            elif choix == '3':
                self.voir_toutes_demandes()
            elif choix == '4':
                break
            else:
                print("❌ Choix invalide!")
                input("\nAppuyez sur Entrée pour continuer...")
    
    def consultation(self):
        """Gère le sous-menu consultation"""
        while True:
            self.afficher_menu_consultation()
            choix = input("\nVotre choix (1-4): ").strip()
            
            if choix == '1':
                self.lister_employes()
            elif choix == '2':
                self.voir_demandes_acceptees()
            elif choix == '3':
                self.voir_demandes_refusees()
            elif choix == '4':
                break
            else:
                print("❌ Choix invalide!")
                input("\nAppuyez sur Entrée pour continuer...")