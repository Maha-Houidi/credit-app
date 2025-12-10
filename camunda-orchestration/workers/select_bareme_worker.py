import time, requests

CAMUNDA_URL = "http://localhost:8080/engine-rest"
BAREME_API = "http://localhost:8082/api/baremes"
TOPIC = "select-bareme"
WORKER_ID = "bareme-worker"

def fetch():
    return requests.post(f"{CAMUNDA_URL}/external-task/fetchAndLock", json={
        "workerId": WORKER_ID,
        "maxTasks": 1,
        "topics": [{"topicName": TOPIC, "lockDuration": 60000}]
    }).json()

def complete(task_id, vars):
    requests.post(f"{CAMUNDA_URL}/external-task/{task_id}/complete",
                  json={"workerId": WORKER_ID, "variables": vars})

while True:
    for task in fetch():
        montant = task["variables"]["montant"]["value"]
        duree = task["variables"]["duree"]["value"]

        r = requests.get(f"{BAREME_API}/select",
                         params={"montant": montant, "duree": duree})

        bareme = r.json()

        complete(task["id"], {"bareme": {"value": bareme, "type": "json"}})

    time.sleep(2)
