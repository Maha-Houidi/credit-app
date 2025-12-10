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
BLACKLIST_API = "http://localhost:8084/api/blacklist/check"
TOPIC = "blacklist-check"
WORKER_ID = "blacklist-worker-1"

def fetch_and_lock():
    try:
        response = requests.post(
            f"{CAMUNDA_URL}/external-task/fetchAndLock",
            json={
                "workerId": WORKER_ID,
                "maxTasks": 1,
                "topics": [{"topicName": TOPIC, "lockDuration": 30000}]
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
    logger.info(f"🚀 WORKER BLACKLIST DÉMARRÉ: {WORKER_ID}")
    logger.info(f"   API: {BLACKLIST_API}")
    logger.info("-" * 50)
    
    while True:
        tasks = fetch_and_lock()
        
        for task in tasks:
            task_id = task["id"]
            variables = task.get("variables", {})
            
            cin = variables.get("clientCin", {}).get("value", "INCONNU")
            
            logger.info(f"🔍 VÉRIFICATION BLACKLIST - CIN: {cin}")
            
            try:
                response = requests.get(
                    f"{BLACKLIST_API}/{cin}",
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    is_blacklisted = result.get("isBlacklisted", False)
                    
                    if is_blacklisted:
                        logger.warning(f"🚫 CLIENT BLACKLISTÉ: {cin}")
                        status = "REFUS_BLACKLIST"
                    else:
                        logger.info(f"✅ CLIENT NON BLACKLISTÉ: {cin}")
                        status = "BLACKLIST_OK"
                    
                    # Variables de résultat
                    result_vars = {
                        "blacklistCheck": {
                            "value": json.dumps(result),
                            "type": "json"
                        },
                        "isBlacklisted": {
                            "value": is_blacklisted,
                            "type": "boolean"
                        },
                        "etape": {
                            "value": status,
                            "type": "string"
                        }
                    }
                    
                    if complete_task(task_id, result_vars):
                        logger.info(f"✅ VÉRIFICATION BLACKLIST TERMINÉE")
                    
                else:
                    logger.error(f"❌ Erreur API Blacklist: {response.status_code}")
                    complete_task(task_id, {
                        "blacklistError": {"value": f"API Error: {response.status_code}", "type": "string"},
                        "etape": {"value": "BLACKLIST_ERROR", "type": "string"}
                    })
                    
            except Exception as e:
                logger.error(f"❌ Erreur connexion API: {e}")
                complete_task(task_id, {
                    "blacklistError": {"value": f"Connection error: {str(e)}", "type": "string"},
                    "etape": {"value": "BLACKLIST_CONNECTION_ERROR", "type": "string"}
                })
        
        time.sleep(2)

if __name__ == "__main__":
    main()