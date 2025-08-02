# Instructions pour Claude Code - Création du Node LLM

## Description du Projet
Créer une application FastAPI qui fonctionne comme un agent LLM avec des outils. L'application écoute sur un port dans WSL et peut exécuter des tâches avec différents outils disponibles.

## Architecture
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
├── permanent_memory.md     # Mémoire partagée entre tous les agents
└── requirements.txt
```

## Endpoints à créer (5 endpoints)

### 1. POST /task
- **Input**: `{"task": "description de la tâche"}`
- **Output**: `{"type": "result|question", "content": "...", "session_id": "uuid auto-généré"}`
- Crée une nouvelle session, traite la tâche avec l'agent

### 2. POST /respond/{session_id}
- **Input**: `{"answer": "réponse utilisateur"}`
- **Output**: `{"type": "result|question", "content": "..."}`
- Continue la conversation après une question de l'agent

### 3. GET /session/{session_id}
- **Output**: `{"session_id": "...", "messages": [...], "status": "active|waiting_user|completed"}`
- Retourne tous les messages d'une session

### 4. GET /sessions
- **Output**: `[{"session_id": "...", "last_message": "...", "status": "..."}]`
- Liste toutes les sessions existantes

### 5. GET /task/{session_id}/progress
- **Output**: Identique à GET /session/{session_id}
- Alias pour le suivi temps réel

## Structure des Messages
Chaque session contient une liste de messages :
```json
{
  "role": "user|assistant|system|tool",
  "content": "contenu du message",
  "timestamp": "ISO timestamp",
  "tool": "nom_outil" (si role=tool),
  "tool_input": {...} (si role=tool),
  "tool_output": {...} (si role=tool)
}
```

## Outils à implémenter

### tools/terminal.py
```python
def run_terminal_command(cmd: str, session_id: str) -> dict:
    # Exécute une commande terminal
    # Limite la sortie à 200 lignes maximum
    # Retourne {"success": bool, "output": str, "error": str}
```

### tools/user_question.py
```python
def ask_user_question(question: str, session_id: str) -> dict:
    # Met la session en statut "waiting_user"
    # Retourne {"type": "question", "content": question}
```

### tools/code_assistant.py
```python
def start_claude_code(task: str, directory: str, session_id: str) -> dict:
    # Lance "claude code" dans un nouveau terminal WSL
    # Utilise subprocess pour démarrer dans le bon répertoire
    # Retourne le statut de lancement
```

### tools/context.py
```python
def clear_context(session_id: str) -> dict:
    # Vide tous les messages de la session
    # Garde juste la mémoire permanente

def save_session(session_id: str, session_data: dict):
    # Sauvegarde dans data/sessions/{session_id}.json

def load_session(session_id: str) -> dict:
    # Charge depuis data/sessions/{session_id}.json

def get_all_sessions() -> list:
    # Liste tous les fichiers dans data/sessions/
```

### tools/permanent_memory.py
```python
def read_permanent_memory() -> str:
    # Lit permanent_memory.md

def add_permanent_note(note: str, category: str = "Notes") -> dict:
    # Ajoute une note dans permanent_memory.md sous la bonne section
    # Crée la section si elle n'existe pas
```

## Fichier permanent_memory.md initial
```markdown
# Mémoire Permanente de l'Agent

## Erreurs à éviter
- Ne jamais utiliser sudo sans vérification
- Toujours faire un backup avant modification importante

## Notes importantes
- Projet principal dans /home/user/project

## Bonnes pratiques apprises
- Utiliser --dry-run pour tester les commandes destructives
```

## Configuration (config.py)
```python
PORT = 8000
MAX_TERMINAL_OUTPUT_LINES = 200
SESSIONS_DIR = "data/sessions"
PERMANENT_MEMORY_FILE = "memory.md"
```

## Logique Agent (agent.py)
L'agent doit :
1. Lire la mémoire permanente au début de chaque tâche
2. Décider quel outil utiliser selon la tâche
3. Exécuter l'outil et interpréter le résultat
4. Soit retourner un résultat final, soit poser une question
5. Sauvegarder tous les échanges dans la session

## Requirements
- fastapi
- uvicorn
- pydantic
- uuid
- subprocess
- json
- os
- datetime

## Commande de lancement
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Note importante** : Créer les dossiers `data/sessions/` et le fichier `permanent_memory.md` au démarrage s'ils n'existent pas.