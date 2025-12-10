# Système Bancaire d'Octroi de Crédit

## Description du Projet

Ce projet implémente un système complet d'octroi de crédit pour une banque en Tunisie. Il est basé sur une **architecture microservices** avec les trois phases principales:

1. **Phase de Simulation et Demande** - Gestion des clients et simulation de crédit
2. **Phase de Scoring** - Évaluation du risque de crédit
3. **Phase de Décision** - Décision automatique d'acceptation ou refus

## Architecture Microservices

```
┌─────────────────────────────────────────────────────────────────┐
│                         API GATEWAY (8080)                      │
└─────────────────────────────────────────────────────────────────┘
  │         │          │          │          │          │
  ▼         ▼          ▼          ▼          ▼          ▼
┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│Client│ │Barème│ │Credit│ │Black-│ │Scor- │ │Decis-│
│Svc   │ │Svc   │ │Svc   │ │list  │ │ing   │ │ion   │
│8081  │ │8082  │ │8083  │ │8084  │ │8085  │ │8086  │
└──────┘ └──────┘ └──────┘ └──────┘ └──────┘ └──────┘
  │         │        │         │        │        │
  └─────────┴────────┴─────────┴────────┴────────┘
           │
           ▼
    ┌─────────────────┐
    │   CAMUNDA       │
    │  (8080:8080)    │
    │  Orchestration  │
    └─────────────────┘
```


## Technologies Utilisées

- **Framework:** Spring Boot 3.1.5
- **Language:** Java 17
- **Base de Données:** PostgreSQL 15
- **Orchestration:** Camunda BPM 7.19
- **Build:** Maven
- **Containerization:** Docker & Docker Compose


## Installation et Démarrage

### Prérequis

- Docker et Docker Compose installés
- Java 17 JDK
- Maven 3.6+
- Python 3.7+
- Git


## Algorithmique du Scoring

```
Score initial = 0

Si salaire > 2000 → Score += 20
Si 1000 < salaire <= 2000 → Score += 10

Si type_contrat == CDI → Score += 30

Si (mensualite / salaire) < 0.45 → Score += 50

Si client en blacklist (BCT) → Score = 0

Évaluation:
- Score < 50 → ROUGE (Refus)
- Score >= 50 → VERT (Acceptation)
```


### Étapes de Démarrage


#### 1. Démarrer les services Docker (Bases de données et Camunda)
```bash
docker-compose up -d
```

Les bases de données PostgreSQL sont automatiquement créées via Docker Compose:

- **client_db** (port 5432)
- **baremes_db** (port 5433)
- **credit_db** (port 5434)
- **scoring_db** (port 5435)
- **decision_db** (port 5436)
- **blacklist_db** (port 5437)
- **camunda_db** (port 5438)

#### 2. Démarrer les microservices

   ```bash
   # Terminal 1
   cd credit-app/client-service
   mvn spring-boot:run
   
   # Terminal 2
   cd credit-app/baremes-service
   mvn spring-boot:run
   
   # Terminal 3
   cd credit-app/credit-service
   mvn spring-boot:run
   
   # Terminal 4
   cd credit-app/scoring-service
   mvn spring-boot:run
   
   # Terminal 5
   cd credit-app/decision-service
   mvn spring-boot:run
   
   # Terminal 6
   cd credit-app/blacklist-service
   mvn spring-boot:run
  ```

#### 3. Démarrer l'interface de simulation 
```bash
cd credit-app/web-interface
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000 in your browser.




