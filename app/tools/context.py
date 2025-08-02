import json
import os
from typing import Dict, List
from datetime import datetime
from ..config import SESSIONS_DIR
from ..models import Session, Message, SessionStatus

def clear_context(session_id: str) -> Dict[str, any]:
    """
    Vide tous les messages de la session.
    Garde juste la mémoire permanente.
    """
    try:
        session_data = load_session(session_id)
        if session_data:
            # Garder seulement le premier message système s'il existe
            system_messages = [msg for msg in session_data["messages"] if msg.get("role") == "system"]
            session_data["messages"] = system_messages
            session_data["last_updated"] = datetime.now().isoformat()
            save_session(session_id, session_data)
            
        return {
            "success": True,
            "output": "Contexte de session vidé",
            "error": ""
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": f"Erreur lors du vidage du contexte : {str(e)}"
        }

def save_session(session_id: str, session_data: dict):
    """
    Sauvegarde dans data/sessions/{session_id}.json
    """
    session_file = os.path.join(SESSIONS_DIR, f"{session_id}.json")
    with open(session_file, 'w', encoding='utf-8') as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2, default=str)

def load_session(session_id: str) -> dict:
    """
    Charge depuis data/sessions/{session_id}.json
    """
    session_file = os.path.join(SESSIONS_DIR, f"{session_id}.json")
    if os.path.exists(session_file):
        with open(session_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def get_all_sessions() -> List[dict]:
    """
    Liste tous les fichiers dans data/sessions/
    """
    sessions = []
    if not os.path.exists(SESSIONS_DIR):
        return sessions
        
    for filename in os.listdir(SESSIONS_DIR):
        if filename.endswith('.json'):
            session_id = filename[:-5]  # Enlever .json
            session_data = load_session(session_id)
            if session_data:
                last_message = ""
                if session_data.get("messages"):
                    last_message = session_data["messages"][-1].get("content", "")[:100]
                
                sessions.append({
                    "session_id": session_id,
                    "last_message": last_message,
                    "status": session_data.get("status", "active"),
                    "last_updated": session_data.get("last_updated", "")
                })
    
    # Trier par dernière mise à jour
    sessions.sort(key=lambda x: x.get("last_updated", ""), reverse=True)
    return sessions