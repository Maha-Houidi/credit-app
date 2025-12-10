#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify
import requests
import json
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# API endpoints
CLIENT_API = "http://localhost:8081/api/clients/get-or-create"
SIMULATE_API = "http://localhost:8083/api/credits/simulate"
BLACKLIST_API = "http://localhost:8084/api/blacklist/check"
SCORING_API = "http://localhost:8085/api/scoring/calculate"
DECISION_API = "http://localhost:8086/api/decisions"


def deterministic_score_from_cin(cin: str) -> int:
    """Fallback deterministic scoring if real API unavailable"""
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


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/process', methods=['POST'])
def process_credit():
    """Main endpoint: process a complete credit application"""
    try:
        data = request.json
        
        cin = data.get('cin', '').strip()
        nom = data.get('nom', '').strip()
        prenom = data.get('prenom', '').strip()
        date_naissance = data.get('dateNaissance', '').strip()
        type_contrat = data.get('typeContrat', '').strip().upper()
        # Accept both 'salaire' and 'salaireMensuel' for flexibility
        salaire = float(data.get('salaire') or data.get('salaireMensuel') or 0) if (data.get('salaire') or data.get('salaireMensuel')) else 0
        montant = float(data.get('montant', 10000))
        duree = int(data.get('duree', 12))
        
        if not cin:
            return jsonify({'success': False, 'error': 'CIN is required'}), 400
        
        result = {
            'steps': [],
            'client': None,
            'simulation': None,
            'blacklist': False,
            'scoring': None,
            'decision': None,
            'final_summary': None
        }
        
        # Step 1: Client creation/retrieval
        logger.info(f"Step 1: Getting/creating client {cin}")
        try:
            payload = {
                'cin': cin,
                'nom': nom,
                'prenom': prenom,
                'dateNaissance': date_naissance,
                'salaireMensuel': salaire
            }
            # Only include typeContrat if it's a valid value (CDI or CDD)
            if type_contrat and type_contrat in ('CDI', 'CDD'):
                payload['typeContrat'] = type_contrat
            
            resp = requests.post(CLIENT_API, json=payload, timeout=5)
            if resp.status_code in (200, 201):
                result['client'] = resp.json()
                result['steps'].append({
                    'name': 'Client Creation',
                    'status': 'success',
                    'data': result['client']
                })
                logger.info(f"✅ Client OK: {result['client'].get('id')}")
            else:
                result['steps'].append({
                    'name': 'Client Creation',
                    'status': 'warning',
                    'data': {'error': f'API returned {resp.status_code}'}
                })
                logger.warning(f"Client API returned {resp.status_code}")
        except Exception as e:
            result['steps'].append({
                'name': 'Client Creation',
                'status': 'error',
                'data': {'error': str(e)}
            })
            logger.error(f"Client API error: {e}")
        
        # Step 2: Credit simulation
        logger.info(f"Step 2: Simulating credit {montant} for {duree} months")
        try:
            payload = {
                'clientCin': cin,
                'montantDemande': montant,
                'dureeDemandee': duree
            }
            resp = requests.post(SIMULATE_API, json=payload, timeout=10)
            if resp.status_code == 200:
                result['simulation'] = resp.json()
                result['steps'].append({
                    'name': 'Credit Simulation',
                    'status': 'success',
                    'data': result['simulation']
                })
                logger.info(f"✅ Simulation OK: ref={result['simulation'].get('referenceDossier')}")
            else:
                error_msg = resp.text if resp.text else f'API returned {resp.status_code}'
                # Try to parse JSON error
                try:
                    error_json = resp.json()
                    if 'message' in error_json:
                        error_msg = error_json['message']
                except:
                    pass
                result['steps'].append({
                    'name': 'Credit Simulation',
                    'status': 'error',
                    'data': {'error': error_msg}
                })
                logger.warning(f"Simulation API returned {resp.status_code}: {error_msg}")
        except Exception as e:
            result['steps'].append({
                'name': 'Credit Simulation',
                'status': 'error',
                'data': {'error': str(e)}
            })
            logger.error(f"Simulation API error: {e}")
        
        # Step 3: Blacklist check
        logger.info(f"Step 3: Checking blacklist for {cin}")
        try:
            resp = requests.get(f"{BLACKLIST_API}/{cin}", timeout=5)
            if resp.status_code == 200:
                b = resp.json()
                if isinstance(b, dict):
                    result['blacklist'] = b.get('blacklisted', False) or b.get('isBlacklisted', False)
                else:
                    result['blacklist'] = bool(b)
                result['steps'].append({
                    'name': 'Blacklist Check',
                    'status': 'success',
                    'data': {'blacklisted': result['blacklist']}
                })
                logger.info(f"✅ Blacklist check: {result['blacklist']}")
            else:
                result['steps'].append({
                    'name': 'Blacklist Check',
                    'status': 'warning',
                    'data': {'error': f'API returned {resp.status_code}'}
                })
        except Exception as e:
            result['steps'].append({
                'name': 'Blacklist Check',
                'status': 'error',
                'data': {'error': str(e)}
            })
            logger.error(f"Blacklist API error: {e}")
        
        # Step 4: Scoring
        logger.info(f"Step 4: Calculating score for {cin}")
        try:
            # Call the scoring API with all required parameters
            scoring_payload = {
                'referenceDossier': result['simulation'].get('referenceDossier') if result['simulation'] else '',
                'clientCin': cin,
                'salaire': salaire if salaire else 0,
                'typeContrat': type_contrat if type_contrat else '',
                'mensualite': result['simulation'].get('mensualite') if result['simulation'] else 0
            }
            
            logger.info(f"Calling scoring API with payload: {scoring_payload}")
            resp = requests.post(SCORING_API, json=scoring_payload, timeout=10)
            
            if resp.status_code == 200:
                scoring_data = resp.json()
                result['scoring'] = {
                    'score': int(scoring_data.get('score', 0)),
                    'evaluation': scoring_data.get('evaluation', 'ROUGE')
                }
                result['steps'].append({
                    'name': 'Scoring',
                    'status': 'success',
                    'data': result['scoring']
                })
                logger.info(f"✅ Scoring: score={result['scoring']['score']} eval={result['scoring']['evaluation']}")
            else:
                error_msg = resp.text if resp.text else f'API returned {resp.status_code}'
                try:
                    error_json = resp.json()
                    if 'message' in error_json:
                        error_msg = error_json['message']
                except:
                    pass
                result['steps'].append({
                    'name': 'Scoring',
                    'status': 'error',
                    'data': {'error': error_msg}
                })
                logger.warning(f"Scoring API returned {resp.status_code}: {error_msg}")
                # Set default scoring on error
                result['scoring'] = {'score': 0, 'evaluation': 'ROUGE'}
        except Exception as e:
            result['steps'].append({
                'name': 'Scoring',
                'status': 'error',
                'data': {'error': str(e)}
            })
            logger.error(f"Scoring API error: {e}")
            result['scoring'] = {'score': 0, 'evaluation': 'ROUGE'}
        
        # Step 5: Decision
        logger.info(f"Step 5: Making decision for {cin}")
        try:
            if result['blacklist']:
                decision = 'REFUS'
                motif = 'BLACKLISTED'
                decision_detail = 'Client is blacklisted'
            else:
                # Decision based on score (>= 50 = ACCEPTE, < 50 = REFUS)
                score = result['scoring'].get('score', 0) if result['scoring'] else 0
                evaluation = result['scoring'].get('evaluation', 'ROUGE') if result['scoring'] else 'ROUGE'
                
                if score >= 50:
                    decision = 'ACCEPTE'
                    motif = 'SCORE_VALID'
                    decision_detail = f'Credit approved - Score {score} >= 50'
                else:
                    decision = 'REFUS'
                    motif = 'SCORE_INSUFFICIENT'
                    decision_detail = f'Credit refused - Score {score} < 50'
            
            result['decision'] = {
                'decision': decision,
                'motif': motif,
                'detail': decision_detail
            }
            result['steps'].append({
                'name': 'Decision',
                'status': 'success',
                'data': result['decision']
            })
            logger.info(f"✅ Decision: {decision} ({motif})")
        except Exception as e:
            result['steps'].append({
                'name': 'Decision',
                'status': 'error',
                'data': {'error': str(e)}
            })
            logger.error(f"Decision error: {e}")
        
        # Final summary
        result['final_summary'] = {
            'cin': cin,
            'nom': nom,
            'prenom': prenom,
            'dateNaissance': date_naissance,
            'typeContrat': type_contrat,
            'salaireMensuel': salaire,
            'montantDemande': montant,
            'dureeMois': duree,
            'referenceDossier': result['simulation'].get('referenceDossier') if result['simulation'] else None,
            'mensualite': result['simulation'].get('mensualite') if result['simulation'] else None,
            'interet': result['simulation'].get('interet') if result['simulation'] else None,
            'score': result['scoring']['score'] if result['scoring'] else None,
            'evaluation': result['scoring']['evaluation'] if result['scoring'] else None,
            'isBlacklisted': result['blacklist'],
            'decision': result['decision']['decision'] if result['decision'] else None,
            'motif': result['decision']['motif'] if result['decision'] else None,
            'processedAt': datetime.now().isoformat()
        }
        
        return jsonify({'success': True, 'data': result})
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
