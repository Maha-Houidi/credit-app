import time
import requests
import json
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

CAMUNDA_URL = "http://localhost:8080/engine-rest"
SIMULATE_API = "http://localhost:8083/api/credits/simulate"
TOPIC = "credit-service"
WORKER_ID = "simulate-worker-1"
LOCK_DURATION = 30000


def fetch_and_lock():
    try:
        response = requests.post(
            f"{CAMUNDA_URL}/external-task/fetchAndLock",
            json={
                "workerId": WORKER_ID,
                "maxTasks": 1,
                "topics": [{"topicName": TOPIC, "lockDuration": LOCK_DURATION}]
            }
        )
        return response.json()
    except Exception as e:
        logger.error(f"❌ Erreur fetchAndLock: {e}")
        return []


def complete_task(task_id, variables):
    try:
        requests.post(
            f"{CAMUNDA_URL}/external-task/{task_id}/complete",
            json={"workerId": WORKER_ID, "variables": variables}
        )
        return True
    except Exception as e:
        logger.error(f"❌ Erreur complétion: {e}")
        return False


def main():
    logger.info(f"🚀 WORKER SIMULATION DÉMARRÉ: {WORKER_ID}")
    logger.info(f"   API: {SIMULATE_API}")
    logger.info("-" * 50)

    while True:
        tasks = fetch_and_lock()

        for task in tasks:
            task_id = task["id"]
            variables = task.get("variables", {})

            cin = variables.get("clientCin", {}).get("value", "") or variables.get("clientCIN", {}).get("value", "")
            montant = variables.get("montant", {}).get("value", variables.get("montantDemande", {}).get("value", 0))
            duree = variables.get("duree", {}).get("value", variables.get("dureeDemandee", {}).get("value", 0))

            logger.info(f"🧮 SIMULATION CRÉDIT pour CIN={cin} montant={montant} duree={duree}")

            payload = {
                "clientCin": cin,
                "montantDemande": montant,
                "dureeDemandee": duree
            }

            try:
                resp = requests.post(SIMULATE_API, json=payload, timeout=10)
                if resp.status_code == 200:
                    result = resp.json()
                    logger.info(f"✅ SIMULATION OK: ref={result.get('referenceDossier')}")

                    vars_out = {
                        "referenceDossier": {"value": result.get('referenceDossier', ''), "type": "string"},
                        "mensualite": {"value": float(result.get('mensualite', 0)), "type": "double"},
                        "interet": {"value": float(result.get('interet', 0)), "type": "double"},
                        "dossierCredit": {"value": json.dumps(result), "type": "json"}
                    }

                    complete_task(task_id, vars_out)
                else:
                    logger.error(f"❌ Erreur API Simulation: {resp.status_code}")
                    complete_task(task_id, {"simulationError": {"value": f"API Error {resp.status_code}", "type": "string"}})
            except Exception as e:
                logger.error(f"❌ Erreur connexion Simulation API: {e}")
                complete_task(task_id, {"simulationError": {"value": str(e), "type": "string"}})

        time.sleep(2)

if __name__ == "__main__":
    main()