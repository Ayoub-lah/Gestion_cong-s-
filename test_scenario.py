"""
Scénario de test minimal pour démontrer les fonctionnalités
"""
import sys
import os

# Ajouter le répertoire courant au chemin Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from services import GestionCongesService

def run_test_scenario():
    """Exécute un scénario de test complet"""
    print("=" * 60)
    print("SCÉNARIO DE TEST DU SYSTÈME DE GESTION DES CONGÉS")
    print("=" * 60)
    
    # Initialisation de la base
    print("\n1. Initialisation de la base de données...")
    DatabaseManager._instance = None  # Force la réinitialisation
    db = DatabaseManager()
    print("✅ Base de données initialisée")
    
    # Création du service
    service = GestionCongesService()
    
    # Création d'employés de test
    print("\n2. Création des employés de test...")
    
    employes_test = [
        ("T001", "Doe", "John", "Informatique", 22),
        ("T002", "Smith", "Jane", "RH", 25),
        ("T003", "Johnson", "Robert", "Comptabilité", 20),
    ]
    
    employes_crees = []
    for emp_data in employes_test:
        try:
            employe = service.ajouter_employe(*emp_data)
            employes_crees.append(employe)
            print(f"   ✅ {employe.prenom} {employe.nom} ({employe.matricule}) - Solde: {employe.solde_conges} jours")
        except ValueError as e:
            print(f"   ❌ Erreur: {e}")
    
    # Création de demandes de congé
    print("\n3. Création de demandes de congé...")
    
    # Demande 1: Congé annuel valide
    print("\n   a. Congé annuel valide (John Doe)")
    john = employes_crees[0]
    try:
        demande1 = service.creer_demande_conge(
            john.id, "Annuel", "2024-06-01", "2024-06-05"
        )
        print(f"      ✅ Demande créée: {demande1.get_type_conge()} du {demande1.date_debut} au {demande1.date_fin}")
        print(f"      Statut: {demande1.statut}")
        print(f"      Jours demandés: {demande1.calculer_jours()}")
        print(f"      Nouveau solde de John: {john.solde_conges} jours")
    except ValueError as e:
        print(f"      ❌ Erreur: {e}")
    
    # Demande 2: Congé annuel avec solde insuffisant
    print("\n   b. Congé annuel avec solde insuffisant (Robert Johnson)")
    robert = employes_crees[2]
    try:
        demande2 = service.creer_demande_conge(
            robert.id, "Annuel", "2024-07-01", "2024-07-30"
        )
        print(f"      ✅ Demande créée: {demande2}")
    except ValueError as e:
        print(f"      ❌ Demande refusée automatiquement: {e}")
    
    # Demande 3: Congé maladie
    print("\n   c. Congé maladie (Jane Smith)")
    jane = employes_crees[1]
    try:
        demande3 = service.creer_demande_conge(
            jane.id, "Maladie", "2024-05-15", "2024-05-17",
            avec_certificat=True
        )
        print(f"      ✅ Demande créée: {demande3}")
        print(f"      Statut: {demande3.statut}")
        print(f"      Solde de Jane inchangé: {jane.solde_conges} jours")
    except ValueError as e:
        print(f"      ❌ Erreur: {e}")
    
    # Traitement des demandes en attente
    print("\n4. Traitement des demandes en attente par le RH...")
    
    demandes_en_attente = service.get_demandes_en_attente()
    print(f"   Nombre de demandes en attente: {len(demandes_en_attente)}")
    
    for demande in demandes_en_attente:
        print(f"\n   📋 Traitement de la demande #{demande.id}:")
        print(f"      Employé: {demande.employe.prenom} {demande.employe.nom}")
        print(f"      Type: {demande.get_type_conge()}")
        print(f"      Jours: {demande.calculer_jours()}")
        
        # Simuler une décision RH
        if demande.employe.matricule == "T001":
            print(f"      Décision: ✅ Acceptée")
            try:
                demande_traitee = service.traiter_demande(
                    demande.id, "accepte", "Congé approuvé"
                )
                print(f"      Nouveau solde de {demande.employe.prenom}: {demande.employe.solde_conges} jours")
            except ValueError as e:
                print(f"      ❌ Erreur lors du traitement: {e}")
        else:
            print(f"      Décision: ❌ Refusée")
            try:
                demande_traitee = service.traiter_demande(
                    demande.id, "refuse", "Raison du refus"
                )
            except ValueError as e:
                print(f"      ❌ Erreur lors du traitement: {e}")
    
    # Consultation finale
    print("\n5. Consultation finale des soldes...")
    
    for employe in employes_crees:
        info = service.verifier_solde_employe(employe.id)
        print(f"\n   👤 {employe.prenom} {employe.nom} ({employe.matricule}):")
        print(f"      Service: {employe.service}")
        print(f"      Solde actuel: {info['solde_actuel']} jours")
        print(f"      Jours consommés: {info['jours_consommes']} jours")
        print(f"      Jours restants: {info['jours_restants']} jours")
        
        # Afficher l'historique des demandes
        demandes = service.get_demandes_par_employe(employe.id)
        if demandes:
            print(f"      Historique des demandes:")
            for d in demandes:
                statut = "✅ Accepté" if d.statut == "Accepté" else "❌ Refusé" if d.statut == "Refusé" else "⏳ En attente"
                print(f"        - {d.get_type_conge()}: {d.date_debut} au {d.date_fin} ({d.calculer_jours()} jours) - {statut}")
    
    print("\n" + "=" * 60)
    print("SCÉNARIO TERMINÉ AVEC SUCCÈS!")
    print("=" * 60)

if __name__ == "__main__":
    run_test_scenario()