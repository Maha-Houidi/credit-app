import time
import requests
import json
import logging

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# URLs API
CAMUNDA_URL = "http://localhost:8080/engine-rest"
CLIENT_API = "http://localhost:8081/api/clients/get-or-create"
TOPIC = "client-service"
WORKER_ID = "client-worker-1"

LOCK_DURATION = 30000

def fetch_and_lock():
    """Récupère et verrouille une tâche externe (topic client-service)"""
    try:
        response = requests.post(
            f"{CAMUNDA_URL}/external-task/fetchAndLock",
            json={
                "workerId": WORKER_ID,
                "maxTasks": 1,
                "topics": [{
                    "topicName": TOPIC,
                    "lockDuration": LOCK_DURATION
                }]
            },
            timeout=10
        )
        return response.json()
    except Exception as e:
        logger.error(f"❌ Erreur fetchAndLock: {e}")
        return []


def complete_task(task_id, variables):
    """Complète une tâche avec les variables résultantes"""
    try:
        response = requests.post(
            f"{CAMUNDA_URL}/external-task/{task_id}/complete",
            json={
                "workerId": WORKER_ID,
                "variables": variables
            },
            timeout=10
        )
        if response.status_code == 204:
            return True
        else:
            logger.error(f"❌ Erreur complétion tâche {task_id}: {response.status_code} {response.text}")
            return False
    except Exception as e:
        logger.error(f"❌ Erreur complétion: {e}")
        return False


def main():
    logger.info(f"🚀 WORKER CLIENT DÉMARRÉ: {WORKER_ID}")
    logger.info(f"   API: {CLIENT_API}")
    logger.info("-" * 50)

    while True:
        try:
            tasks = fetch_and_lock()

            for task in tasks:
                task_id = task["id"]
                variables = task.get("variables", {})

                cin = variables.get("clientCin", {}).get("value", "") or variables.get("clientCIN", {}).get("value", "")

                logger.info(f"👤 Récupération/création client pour CIN={cin}")

                payload = {"cin": cin}

                try:
                    resp = requests.post(CLIENT_API, json=payload, timeout=10)
                    if resp.status_code in (200, 201):
                        client = resp.json()
                        vars_out = {
                            "client": {"value": json.dumps(client), "type": "json"},
                            "clientId": {"value": client.get('id'), "type": "string"},
                            "clientCin": {"value": client.get('cin'), "type": "string"},
                            "salaireMensuel": {"value": float(client.get('salaireMensuel', 0)), "type": "double"},
                            "typeContrat": {"value": client.get('typeContrat', ''), "type": "string"},
                            "etape": {"value": "client_processed", "type": "string"}
                        }
                        complete_task(task_id, vars_out)
                    else:
                        logger.error(f"❌ Erreur API Client: {resp.status_code}")
                        complete_task(task_id, {"clientError": {"value": f"API Error {resp.status_code}", "type": "string"}})
                except Exception as e:
                    logger.error(f"❌ Erreur connexion Client API: {e}")
                    complete_task(task_id, {"clientError": {"value": str(e), "type": "string"}})

        except KeyboardInterrupt:
            logger.info("⏹️  Arrêt du worker (Ctrl+C)")
            break
        except Exception as e:
            logger.error(f"⚠️  Erreur dans la boucle principale: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()