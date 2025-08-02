#!/usr/bin/env python3
"""
Test plus complexe pour la fonctionnalité de boucle d'agents
"""

import sys
import os

# Ajouter le répertoire app au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.agent import LLMAgent
from app.config import OpenAIConfig

def test_complex_loop():
    """Test la fonctionnalité de boucle avec une tâche plus complexe"""
    try:
        # Configuration OpenAI (utilise les variables d'environnement)
        config = OpenAIConfig.from_env()
        
        # Créer l'agent avec une limite de 8 itérations pour le test
        agent = LLMAgent(config, max_iterations=8)
        
        # Test: Tâche complexe nécessitant plusieurs outils
        print("=== Test de boucle complexe ===")
        task = "Peux-tu créer un dossier 'test_agent', y créer un fichier 'info.txt' avec la date actuelle, puis lister le contenu du dossier et ajouter un résumé à la mémoire ?"
        
        response = agent.process_task(task)
        print(f"Type: {response['type']}")
        print(f"Content: {response['content']}")
        print(f"Session ID: {response['session_id']}")
        
        # Vérifier si les fichiers de session ont été créés
        sessions_dir = "sessions"
        if os.path.exists(sessions_dir):
            files = os.listdir(sessions_dir)
            print(f"Fichiers de session créés: {len(files)} fichiers")
            
            # Lire le fichier le plus récent
            if files:
                latest_file = max([os.path.join(sessions_dir, f) for f in files], key=os.path.getmtime)
                print(f"Analyse du fichier de session le plus récent:")
                with open(latest_file, 'r', encoding='utf-8') as f:
                    import json
                    session_data = json.load(f)
                    
                    # Compter les messages par type
                    message_counts = {}
                    tool_usage = {}
                    
                    for msg in session_data['messages']:
                        role = msg['role']
                        message_counts[role] = message_counts.get(role, 0) + 1
                        
                        if msg.get('tool'):
                            tool = msg['tool']
                            tool_usage[tool] = tool_usage.get(tool, 0) + 1
                    
                    print(f"Messages par rôle: {message_counts}")
                    print(f"Utilisation des outils: {tool_usage}")
                    print(f"Nombre total de messages: {len(session_data['messages'])}")
                    print(f"Statut final: {session_data['status']}")
        
        print("\n" + "="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_complex_loop()
    if success:
        print("Test complexe terminé avec succès!")
    else:
        print("Test complexe échoué!")
        sys.exit(1)