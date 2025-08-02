# Node LLM Agent

Application FastAPI qui fonctionne comme un agent LLM avec des outils. L'application écoute sur un port dans WSL et peut exécuter des tâches avec différents outils disponibles.

## Structure du projet

```
app/
├── main.py                 # FastAPI app + 5 endpoints
├── agent.py                # Logique principale de l'agent
├── models.py               # Modèles Pydantic
├── config.py               # Configuration
├── tools/                  # Un fichier par outil
│   ├── __init__.py
│   ├── terminal.py         # Exécuter commandes terminal
│   ├── user_question.py    # Poser questions à l'utilisateur
│   ├── code_assistant.py   # Lancer Claude Code
│   ├── context.py          # Gérer sessions et contexte
│   └── permanent_memory.py # Gérer mémoire permanente
├── data/
│   └── sessions/           # Stockage sessions (fichiers JSON)
└── permanent_memory.md     # Mémoire partagée entre tous les agents
```

## Installation

1. Créer un environnement virtuel :
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

2. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## Démarrage

### Option 1 : Script de démarrage
```bash
source venv/bin/activate
python start.py
```

### Option 2 : Uvicorn directement
```bash
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

L'application sera disponible sur :
- **API** : http://localhost:8000
- **Documentation** : http://localhost:8000/docs
- **Interface alternative** : http://localhost:8000/redoc
- **Health check** : http://localhost:8000/health

## Endpoints

### 1. POST /task
Crée une nouvelle session et traite la tâche avec l'agent.
```json
// Input
{
  "task": "description de la tâche"
}

// Output
{
  "type": "result|question",
  "content": "...",
  "session_id": "uuid auto-généré"
}
```

### 2. POST /respond/{session_id}
Continue la conversation après une question de l'agent.
```json
// Input
{
  "answer": "réponse utilisateur"
}

// Output
{
  "type": "result|question",
  "content": "..."
}
```

### 3. GET /session/{session_id}
Retourne tous les messages d'une session.
```json
// Output
{
  "session_id": "...",
  "messages": [...],
  "status": "active|waiting_user|completed"
}
```

### 4. GET /sessions
Liste toutes les sessions existantes.
```json
// Output
[
  {
    "session_id": "...",
    "last_message": "...",
    "status": "..."
  }
]
```

### 5. GET /task/{session_id}/progress
Alias pour le suivi temps réel (identique à GET /session/{session_id}).

## Outils disponibles

- **terminal** : Exécute des commandes terminal (sécurisé)
- **user_question** : Pose des questions à l'utilisateur
- **code_assistant** : Lance Claude Code dans un répertoire
- **context** : Gère les sessions et le contexte
- **permanent_memory** : Gère la mémoire permanente

## Exemples d'utilisation

### Créer une tâche
```bash
curl -X POST "http://localhost:8000/task" \
  -H "Content-Type: application/json" \
  -d '{"task": "ls -la"}'
```

### Répondre à une question
```bash
curl -X POST "http://localhost:8000/respond/SESSION_ID" \
  -H "Content-Type: application/json" \
  -d '{"answer": "/home/user/project"}'
```

### Récupérer une session
```bash
curl "http://localhost:8000/session/SESSION_ID"
```

## Sécurité

- Les commandes dangereuses sont filtrées (rm -rf /, sudo rm, etc.)
- Timeout de 30 secondes pour les commandes terminal
- Sortie limitée à 200 lignes maximum
- Validation des entrées avec Pydantic

## Configuration

Les paramètres sont configurables dans `app/config.py` :
- `PORT` : Port d'écoute (défaut: 8000)
- `MAX_TERMINAL_OUTPUT_LINES` : Limite de sortie terminal (défaut: 200)
- `SESSIONS_DIR` : Répertoire des sessions
- `PERMANENT_MEMORY_FILE` : Fichier de mémoire permanente