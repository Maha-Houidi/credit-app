import requests
import json
import sys
from datetime import datetime

CAMUNDA_URL = "http://localhost:8080/engine-rest"
CLIENT_API = "http://localhost:8081/api/clients"
PROCESS_KEY = "credit_process"

def collect_client_and_credit_data():
    """Collecte les données client et crédit depuis le terminal"""
    print("\n" + "="*60)
    print("📋 SAISIE DES DONNÉES POUR DEMANDE DE CRÉDIT")
    print("="*60)
    
    data = {}
    
    # Informations client
    print("\n--- INFORMATIONS CLIENT ---")
    data["cin"] = input("CIN (8 chiffres): ").strip()
    data["nom"] = input("Nom: ").strip()
    data["prenom"] = input("Prénom: ").strip()
    data["dateNaissance"] = input("Date de naissance (YYYY-MM-DD): ").strip()
    
    # Informations professionnelles
    try:
        data["salaireMensuel"] = float(input("Salaire mensuel : ").strip())
    except ValueError:
        print("⚠️  Salaire invalide, utilisation de 0")
        data["salaireMensuel"] = 0
    
    data["typeContrat"] = input("Type de contrat (CDI/CDD/...): ").strip()
    
    # Informations crédit
    print("\n--- INFORMATIONS CRÉDIT ---")
    try:
        data["montantDemande"] = float(input("Montant du crédit demandé : ").strip())
        data["dureeDemandee"] = int(input("Durée du crédit (mois): ").strip())
    except ValueError:
        print("❌ Données numériques invalides")
        return None
    
    # Affichage récapitulatif
    print("\n" + "-"*60)
    print("📊 RÉCAPITULATIF:")
    print("-"*60)
    for key, value in data.items():
        print(f"  {key}: {value}")
    
    confirm = input("\n✅ Confirmer et démarrer le processus ? (O/N): ").strip().upper()
    
    if confirm == "O":
        return data
    else:
        print("❌ Annulé par l'utilisateur")
        return None

def start_camunda_process(client_data, credit_data):
    """Démarre le processus Camunda avec toutes les données"""
    
    # Fusionner les données
    all_data = {**client_data, **credit_data}
    
    # Préparer les variables pour Camunda
    variables = {
        "client": {
            "value": json.dumps({
                "cin": all_data["cin"],
                "nom": all_data["nom"],
                "prenom": all_data["prenom"],
                "dateNaissance": all_data["dateNaissance"],
                "salaireMensuel": all_data["salaireMensuel"],
                "typeContrat": all_data["typeContrat"]
            }),
            "type": "json"
        },
        "credit": {
            "value": json.dumps({
                "montantDemande": all_data["montantDemande"],
                "dureeDemandee": all_data["dureeDemandee"],
                "clientCin": all_data["cin"]
            }),
            "type": "json"
        },
        "clientCin": {
            "value": all_data["cin"],
            "type": "string"
        },
        "montantDemande": {
            "value": all_data["montantDemande"],
            "type": "double"
        },
        "dureeDemandee": {
            "value": all_data["dureeDemandee"],
            "type": "integer"
        }
    }
    
    print("\n🚀 Démarrage du processus Camunda...")
    
    # Démarrer le processus
    response = requests.post(
        f"{CAMUNDA_URL}/process-definition/key/{PROCESS_KEY}/start",
        json={
            "variables": variables,
            "businessKey": f"credit-{all_data['cin']}-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "withVariablesInReturn": True
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n🎉 PROCESSUS DÉMARRÉ AVEC SUCCÈS !")
        print(f"   ID Processus: {result.get('id')}")
        print(f"   Clé métier: {result.get('businessKey')}")
        print(f"   CIN Client: {all_data['cin']}")
        print(f"   Montant: {all_data['montantDemande']}€")
        print(f"   Durée: {all_data['dureeDemandee']} mois")
        print("\n⏳ Le processus s'exécute maintenant automatiquement...")
        print("   Suivez l'avancement dans les logs des workers.")
        return result
    else:
        print(f"❌ Erreur démarrage processus: {response.status_code}")
        print(f"   Détail: {response.text}")
        return None

def main():
    """Point d'entrée principal"""
    print("\n" + "="*60)
    print("💳 SYSTÈME DE SIMULATION DE CRÉDIT AUTOMATISÉ")
    print("="*60)
    
    print("\nOptions:")
    print("1. Saisir manuellement les données client")
    print("2. Utiliser des données de test")
    print("3. Quitter")
    
    choice = input("\nVotre choix (1-3): ").strip()
    
    if choice == "1":
        # Collecter les données
        data = collect_client_and_credit_data()
        if not data:
            return
        
        # Séparer données client et crédit
        client_data = {
            "cin": data["cin"],
            "nom": data["nom"],
            "prenom": data["prenom"],
            "dateNaissance": data["dateNaissance"],
            "salaireMensuel": data["salaireMensuel"],
            "typeContrat": data["typeContrat"]
        }
        
        credit_data = {
            "montantDemande": data["montantDemande"],
            "dureeDemandee": data["dureeDemandee"],
            "clientCin": data["cin"]
        }
        
        # Démarrer le processus
        start_camunda_process(client_data, credit_data)
        
    elif choice == "2":
        # Données de test
        print("\nUtilisation des données de test...")
        client_data = {
            "cin": "12345678",
            "nom": "Dupont",
            "prenom": "Jean",
            "dateNaissance": "1985-03-15",
            "salaireMensuel": 2500,
            "typeContrat": "CDI"
        }
        
        credit_data = {
            "montantDemande": 30000,
            "dureeDemandee": 48,
            "clientCin": "12345678"
        }
        
        start_camunda_process(client_data, credit_data)
        
    elif choice == "3":
        print("👋 Au revoir!")
    else:
        print("❌ Choix invalide")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")