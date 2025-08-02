#!/usr/bin/env python3
"""
Script de test pour la fonctionnalité de boucle d'agents
"""

import sys
import os

# Ajouter le répertoire app au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.agent import LLMAgent
from app.config import OpenAIConfig

def test_agent_loop():
    """Test la fonctionnalité de boucle d'agents"""
    try:
        # Configuration OpenAI (utilise les variables d'environnement)
        config = OpenAIConfig.from_env()
        
        # Créer l'agent avec une limite de 5 itérations pour le test
        agent = LLMAgent(config, max_iterations=5)
        
        # Test 1: Commande simple qui pourrait déclencher plusieurs outils
        print("=== Test 1: Commande simple ===")
        task = "Peux-tu me dire quelle heure il est et ajouter cette information à la mémoire ?"
        
        response = agent.process_task(task)
        print(f"Type: {response['type']}")
        print(f"Content: {response['content']}")
        print(f"Session ID: {response['session_id']}")
        
        # Vérifier si les fichiers de session ont été créés
        sessions_dir = "sessions"
        if os.path.exists(sessions_dir):
            files = os.listdir(sessions_dir)
            print(f"Fichiers de session créés: {files}")
            
            # Lire le fichier le plus récent
            if files:
                latest_file = max([os.path.join(sessions_dir, f) for f in files], key=os.path.getmtime)
                print(f"Contenu du fichier de session le plus récent ({latest_file}):")
                with open(latest_file, 'r', encoding='utf-8') as f:
                    import json
                    session_data = json.load(f)
                    print(json.dumps(session_data, indent=2, ensure_ascii=False))
        
        print("\n" + "="*50 + "\n")
        
        return True
        
    except Exception as e:
        print(f"Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_agent_loop()
    if success:
        print("Test terminé avec succès!")
    else:
        print("Test échoué!")
        sys.exit(1)