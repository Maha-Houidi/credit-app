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
DECISION_API = "http://localhost:8086/api/decisions"
TOPIC = "decision-service"
WORKER_ID = "decision-worker-1"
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
    logger.info(f"🚀 WORKER DECISION DÉMARRÉ: {WORKER_ID}")
    logger.info(f"   API: {DECISION_API}")
    logger.info("-" * 50)

    while True:
        tasks = fetch_and_lock()

        for task in tasks:
            task_id = task["id"]
            variables = task.get("variables", {})

            cin = variables.get("clientCin", {}).get("value", "") or variables.get("clientCIN", {}).get("value", "")
            score = variables.get("score", {}).get("value", None)
            is_blacklisted = variables.get("isBlacklisted", {}).get("value", False)

            # immediate refuse if blacklisted
            if is_blacklisted:
                logger.info(f"⛔ Client {cin} blacklisted -> REFUS")
                vars_out = {
                    "decision": {"value": "REFUS", "type": "string"},
                    "motif": {"value": "BLACKLISTED", "type": "string"},
                    "decisionDetail": {"value": json.dumps({"reason": "blacklist"}), "type": "json"}
                }
                complete_task(task_id, vars_out)
                continue

            # deterministic decision logic: score threshold
            final_decision = "REFUS"
            motif = "LOW_SCORE"
            try:
                sc = int(score) if score is not None else 0
                if sc >= 50:
                    final_decision = "ACCEPTE"
                    motif = "SCORE_OK"
                else:
                    final_decision = "REFUS"
                    motif = "SCORE_LOW"

                # optionally call decision API
                payload = {"clientCin": cin, "score": sc, "suggestedDecision": final_decision}
                try:
                    resp = requests.post(DECISION_API, json=payload, timeout=5)
                    if resp.status_code in (200, 201):
                        dec = resp.json()
                        logger.info(f"✅ Decision API returned: {dec}")
                        # allow external system to override
                        final_decision = dec.get('decision', final_decision)
                        motif = dec.get('motif', motif)
                except Exception as e:
                    logger.debug(f"Decision API not reachable or failed: {e}")

                vars_out = {
                    "decision": {"value": final_decision, "type": "string"},
                    "motif": {"value": motif, "type": "string"},
                    "decisionDetail": {"value": json.dumps({"score": sc, "motif": motif}), "type": "json"}
                }

                complete_task(task_id, vars_out)

            except Exception as e:
                logger.error(f"❌ Erreur Decision worker: {e}")
                complete_task(task_id, {"decisionError": {"value": str(e), "type": "string"}})

        time.sleep(1)

if __name__ == "__main__":
    main()