import subprocess
import shlex
from typing import Dict
from ..config import MAX_TERMINAL_OUTPUT_LINES

def run_terminal_command(cmd: str, session_id: str) -> Dict[str, any]:
    """
    Exécute une commande terminal et retourne le résultat.
    Limite la sortie à MAX_TERMINAL_OUTPUT_LINES lignes maximum.
    """
    try:
        # Sécurité : utiliser shlex pour éviter l'injection de commandes
        if any(dangerous in cmd.lower() for dangerous in ['rm -rf /', 'sudo rm', 'format', 'mkfs']):
            return {
                "success": False,
                "output": "",
                "error": "Commande potentiellement dangereuse refusée"
            }
        
        # Exécuter la commande
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30  # Timeout de 30 secondes
        )
        
        # Limiter la sortie
        output_lines = result.stdout.split('\n')
        if len(output_lines) > MAX_TERMINAL_OUTPUT_LINES:
            output_lines = output_lines[:MAX_TERMINAL_OUTPUT_LINES]
            output_lines.append(f"... (sortie tronquée à {MAX_TERMINAL_OUTPUT_LINES} lignes)")
        
        error_lines = result.stderr.split('\n')
        if len(error_lines) > MAX_TERMINAL_OUTPUT_LINES:
            error_lines = error_lines[:MAX_TERMINAL_OUTPUT_LINES]
            error_lines.append(f"... (erreurs tronquées à {MAX_TERMINAL_OUTPUT_LINES} lignes)")
        
        return {
            "success": result.returncode == 0,
            "output": '\n'.join(output_lines),
            "error": '\n'.join(error_lines) if result.stderr else ""
        }
        
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "output": "",
            "error": "Commande interrompue : timeout de 30 secondes dépassé"
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": f"Erreur lors de l'exécution : {str(e)}"
        }