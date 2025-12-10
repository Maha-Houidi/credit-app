#!/usr/bin/env python3
import time
import requests
import json
import logging
import sys
import argparse

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

CAMUNDA_URL = "http://localhost:8080/engine-rest"
CLIENT_API = "http://localhost:8081/api/clients/get-or-create"
SIMULATE_API = "http://localhost:8083/api/credits/simulate"
BLACKLIST_API = "http://localhost:8084/api/blacklist/check"
SCORING_API = "http://localhost:8085/api/scoring/calculate"
DECISION_API = "http://localhost:8086/api/decisions"

TOPIC = "full-process"
WORKER_ID = "full-process-worker-1"
LOCK_DURATION = 30000


def deterministic_score_from_cin(cin: str) -> int:
    if not cin:
        return 0
    if cin.startswith("ACCEPT"):
        return 80
    if cin.startswith("REFUSE"):
        return 20
    try:
        return int(sum(ord(c) for c in cin) % 100)
    except Exception:
        return 50


def run_full_process(cin: str, montant: float = 0.0, duree: int = 0, nom: str = None, prenom: str = None, salaire: float = None, type_contrat: str = None) -> dict:
    logger.info(f"START full process for CIN={cin} montant={montant} duree={duree}")
    result = {
        "client": None,
        "simulation": None,
        "isBlacklisted": False,
        "score": None,
        "evaluation": None,
        "decision": None,
        "motif": None
    }

    # 1) client creation / retrieval
    try:
        client_payload = {"cin": cin}
        if nom:
            client_payload["nom"] = nom
        if prenom:
            client_payload["prenom"] = prenom
        if salaire is not None:
            client_payload["salaireMensuel"] = salaire
        if type_contrat:
            client_payload["typeContrat"] = type_contrat

        resp = requests.post(CLIENT_API, json=client_payload, timeout=5)
        if resp.status_code in (200, 201):
            result["client"] = resp.json()
            logger.info(f"Client OK: id={result['client'].get('id')} cin={result['client'].get('cin')}")
        else:
            logger.warning(f"Client API returned {resp.status_code}, continuing with CIN only")
    except Exception as e:
        logger.warning(f"Client API error: {e}")

    # 2) simulation
    try:
        payload = {"clientCin": cin, "montantDemande": montant, "dureeDemandee": duree}
        resp = requests.post(SIMULATE_API, json=payload, timeout=5)
        if resp.status_code == 200:
            sim = resp.json()
            result["simulation"] = sim
            logger.info(f"Simulation OK: ref={sim.get('referenceDossier')} mensualite={sim.get('mensualite')}")
        else:
            logger.warning(f"Simulation API returned {resp.status_code}")
    except Exception as e:
        logger.warning(f"Simulation API error: {e}")

    # 3) blacklist check
    try:
        resp = requests.get(f"{BLACKLIST_API}/{cin}", timeout=5)
        if resp.status_code == 200:
            b = resp.json()
            # assume API returns {"blacklisted": true/false} or boolean
            if isinstance(b, dict):
                is_blacklisted = b.get("blacklisted", False) or b.get("isBlacklisted", False)
            else:
                is_blacklisted = bool(b)
            result["isBlacklisted"] = is_blacklisted
            logger.info(f"Blacklist check: {is_blacklisted}")
        else:
            logger.warning(f"Blacklist API returned {resp.status_code}")
    except Exception as e:
        logger.warning(f"Blacklist API error: {e}")

    # 4) scoring
    # prefer using provided salaire if available for more realistic scoring
    if salaire is not None:
        # simple heuristic: higher salary -> higher score boost
        base = deterministic_score_from_cin(cin)
        bonus = min(int(salaire / 1000), 20)  # small bonus up to +20
        score_value = min(100, base + bonus)
    else:
        score_value = deterministic_score_from_cin(cin)

    evaluation = "GOOD" if score_value >= 50 else "BAD"
    result["score"] = score_value
    result["evaluation"] = evaluation
    logger.info(f"Scoring: score={score_value} evaluation={evaluation}")

    # optionally call remote scoring service (disabled by default for deterministic behaviour)
    try:
        # uncomment to call real service
        # resp = requests.post(SCORING_API, json={"clientCin": cin, "salaireMensuel": salaire}, timeout=5)
        # if resp.status_code == 200:
        #     data = resp.json()
        #     result['score'] = int(data.get('score', result['score']))
        #     result['evaluation'] = data.get('evaluation', result['evaluation'])
        pass
    except Exception:
        pass

    # 5) decision
    if result["isBlacklisted"]:
        final_decision = "REFUS"
        motif = "BLACKLISTED"
    else:
        if result["score"] >= 50:
            final_decision = "ACCEPTE"
            motif = "SCORE_OK"
        else:
            final_decision = "REFUS"
            motif = "SCORE_LOW"

    # try to notify decision API
    try:
        payload = {"clientCin": cin, "score": result['score'], "decision": final_decision}
        resp = requests.post(DECISION_API, json=payload, timeout=5)
        if resp.status_code in (200, 201):
            dec = resp.json()
            final_decision = dec.get('decision', final_decision)
            motif = dec.get('motif', motif)
    except Exception:
        pass

    result["decision"] = final_decision
    result["motif"] = motif

    # print summary
    logger.info("--- FINAL DECISION ---")
    logger.info(json.dumps({
        "cin": cin,
        "nom": nom,
        "prenom": prenom,
        "typeContrat": type_contrat,
        "referenceDossier": (result.get('simulation') or {}).get('referenceDossier'),
        "score": result['score'],
        "salaire": salaire,
        "isBlacklisted": result['isBlacklisted'],
        "decision": result['decision'],
        "motif": result['motif']
    }, indent=2, ensure_ascii=False))

    return result


# Camunda external-task loop (optional)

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
        logger.error(f"fetchAndLock error: {e}")
        return []


def complete_task(task_id, variables):
    try:
        requests.post(
            f"{CAMUNDA_URL}/external-task/{task_id}/complete",
            json={"workerId": WORKER_ID, "variables": variables}
        )
        return True
    except Exception as e:
        logger.error(f"complete error: {e}")
        return False


def run_worker_loop(poll_interval=2):
    logger.info("Starting full-process external-task worker loop")
    while True:
        tasks = fetch_and_lock()
        for task in tasks:
            tid = task['id']
            vars_in = task.get('variables', {})
            cin = vars_in.get('clientCin', {}).get('value', '') or vars_in.get('clientCIN', {}).get('value', '')
            montant = vars_in.get('montant', {}).get('value', vars_in.get('montantDemande', {}).get('value', 0))
            duree = vars_in.get('duree', {}).get('value', vars_in.get('dureeDemandee', {}).get('value', 0))
            nom = vars_in.get('nom', {}).get('value', None)
            prenom = vars_in.get('prenom', {}).get('value', None)
            salaire = vars_in.get('salaireMensuel', {}).get('value', None)
            type_contrat = vars_in.get('typeContrat', {}).get('value', None)

            res = run_full_process(cin, float(montant or 0), int(duree or 0), nom=nom, prenom=prenom, salaire=(float(salaire) if salaire is not None else None), type_contrat=type_contrat)

            vars_out = {
                "decision": {"value": res['decision'], "type": "string"},
                "motif": {"value": res['motif'], "type": "string"},
                "score": {"value": int(res['score']), "type": "integer"},
                "isBlacklisted": {"value": bool(res['isBlacklisted']), "type": "boolean"}
            }
            complete_task(tid, vars_out)
        time.sleep(poll_interval)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Full process worker: run standalone or as external-task worker')
    parser.add_argument('--worker', action='store_true', help='Run as Camunda external-task worker loop')
    parser.add_argument('--once', action='store_true', help='Run one interactive full process (deprecated)')
    parser.add_argument('--cin', type=str, help='Client CIN (optional, if provided will skip interactive prompt)')
    parser.add_argument('--nom', type=str, help='Nom du client (optional)')
    parser.add_argument('--prenom', type=str, help='Prenom du client (optional)')
    parser.add_argument('--salaire', type=float, help='Salaire mensuel du client (optional)')
    parser.add_argument('--typeContrat', type=str, help='Type de contrat (CDD or CDI) (optional)')
    parser.add_argument('--montant', type=float, default=10000.0, help='Montant demande (optional)')
    parser.add_argument('--duree', type=int, default=12, help='Duree demande (optional)')
    args = parser.parse_args()

    if args.worker:
        run_worker_loop()
    else:
        # Interactive mode when running without --worker
        if args.cin:
            cin = args.cin
            nom = args.nom
            prenom = args.prenom
            salaire = args.salaire
            montant = args.montant
            duree = args.duree
            type_contrat = args.typeContrat
        else:
            print('\n--- Full process interactive input ---\n')
            try:
                cin = input('CIN: ').strip()
                nom = input('Nom: ').strip() or None
                prenom = input('Prenom: ').strip() or None
                contrat_raw = input('Type de contrat (CDD/CDI, leave empty if unknown): ').strip().upper()
                type_contrat = contrat_raw if contrat_raw in ('CDD', 'CDI') else None
                salaire_raw = input('Salaire mensuel (numeric, leave empty if unknown): ').strip()
                salaire = float(salaire_raw) if salaire_raw else None
                montant_raw = input(f'Montant de credit (default {args.montant}): ').strip()
                montant = float(montant_raw) if montant_raw else args.montant
                duree_raw = input(f'Duree en mois (default {args.duree}): ').strip()
                duree = int(duree_raw) if duree_raw else args.duree
            except KeyboardInterrupt:
                print('\nAborted by user')
                sys.exit(1)
            except Exception as e:
                print(f'Input error: {e}')
                sys.exit(1)

        # run the full process once with collected values
        run_full_process(cin, montant, duree, nom=nom, prenom=prenom, salaire=salaire, type_contrat=type_contrat)
