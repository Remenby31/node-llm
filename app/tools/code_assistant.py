import subprocess
import os
from typing import Dict

def start_claude_code(task: str, directory: str, session_id: str) -> Dict[str, any]:
    """
    Lance "claude code" dans un nouveau terminal WSL.
    Utilise subprocess pour démarrer dans le bon répertoire.
    """
    try:
        # Vérifier que le répertoire existe
        if not os.path.exists(directory):
            return {
                "success": False,
                "output": "",
                "error": f"Le répertoire {directory} n'existe pas"
            }
        
        # Préparer la commande pour lancer Claude Code
        # Note: Ceci lance claude code en arrière-plan
        cmd = f'cd "{directory}" && claude code "{task}"'
        
        # Lancer en arrière-plan dans un nouveau processus
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=directory
        )
        
        return {
            "success": True,
            "output": f"Claude Code lancé dans {directory} avec la tâche: {task}",
            "error": "",
            "process_id": process.pid
        }
        
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": f"Erreur lors du lancement de Claude Code : {str(e)}"
        }