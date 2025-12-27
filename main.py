"""
Point d'entrée principal de l'application
"""
from console_ui import ConsoleUI

def main():
    """Fonction principale"""
    print("Lancement du système de gestion des congés...")
    print("Initialisation de la base de données...")
    
    # Créer et lancer l'interface console
    try:
        ui = ConsoleUI()
        ui.run()
    except KeyboardInterrupt:
        print("\n\nApplication interrompue par l'utilisateur.")
    except Exception as e:
        print(f"\n❌ Une erreur est survenue: {e}")
        print("Veuillez vérifier que la base de données est accessible.")

if __name__ == "__main__":
    main()