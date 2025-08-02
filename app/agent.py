import uuid
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from .models import Session, Message, MessageRole, SessionStatus, ResponseType, ToolResult
from .tools.terminal import run_terminal_command
from .tools.user_question import ask_user_question
from .tools.code_assistant import start_claude_code
from .tools.context import save_session, load_session, clear_context
from .tools.permanent_memory import read_permanent_memory, add_permanent_note
from .openai_client import OpenAIClient
from .config import OpenAIConfig

class LLMAgent:
    def __init__(self, openai_config: OpenAIConfig = None, max_iterations: int = 10):
        self.available_tools = {
            "terminal": run_terminal_command,
            "user_question": ask_user_question,
            "code_assistant": start_claude_code,
            "clear_context": clear_context,
            "add_memory": add_permanent_note
        }
        
        self.max_iterations = max_iterations  # Limite pour éviter les boucles infinies
        
        # Configuration OpenAI (obligatoire)
        if openai_config is None:
            try:
                openai_config = OpenAIConfig.from_env()
            except ValueError:
                raise ValueError("Configuration OpenAI requise. Utilisez les variables d'environnement ou configurez via l'API.")
        
        self.openai_client = OpenAIClient(openai_config)
    
    def _save_session_with_timestamp(self, session: Session) -> None:
        """Sauvegarde la session avec un nom de fichier basé sur la date et l'heure"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{session.session_id[:8]}.json"
        
        # Créer le dossier sessions s'il n'existe pas
        sessions_dir = "sessions"
        if not os.path.exists(sessions_dir):
            os.makedirs(sessions_dir)
        
        filepath = os.path.join(sessions_dir, filename)
        
        # Convertir en dict pour la sérialisation JSON
        session_dict = session.dict()
        
        # Convertir les datetime en string pour JSON
        for message in session_dict["messages"]:
            if isinstance(message["timestamp"], datetime):
                message["timestamp"] = message["timestamp"].isoformat()
        
        session_dict["created_at"] = session_dict["created_at"].isoformat() if isinstance(session_dict["created_at"], datetime) else session_dict["created_at"]
        session_dict["last_updated"] = session_dict["last_updated"].isoformat() if isinstance(session_dict["last_updated"], datetime) else session_dict["last_updated"]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session_dict, f, indent=2, ensure_ascii=False)
    
    def process_task(self, task: str) -> Dict[str, any]:
        """
        Traite une nouvelle tâche et crée une session.
        """
        session_id = str(uuid.uuid4())
        
        # Lire la mémoire permanente
        permanent_memory = read_permanent_memory()
        
        # Créer la session
        now = datetime.now()
        session = Session(
            session_id=session_id,
            messages=[],
            status=SessionStatus.ACTIVE,
            created_at=now,
            last_updated=now
        )
        
        # Ajouter le message système avec la mémoire permanente
        if permanent_memory:
            system_msg = Message(
                role=MessageRole.SYSTEM,
                content=f"Mémoire permanente:\n{permanent_memory}",
                timestamp=now
            )
            session.messages.append(system_msg)
        
        # Ajouter la tâche utilisateur
        user_msg = Message(
            role=MessageRole.USER,
            content=task,
            timestamp=now
        )
        session.messages.append(user_msg)
        
        # Traiter la tâche avec boucle d'agents
        response = self._process_with_loop(session)
        
        # Mettre à jour le statut de la session
        if response.get("type") == "question":
            session.status = SessionStatus.WAITING_USER
        else:
            session.status = SessionStatus.COMPLETED
        
        session.last_updated = datetime.now()
        
        # Sauvegarder la session avec timestamp
        self._save_session_with_timestamp(session)
        save_session(session_id, session.dict())
        
        return {
            "type": response.get("type", "result"),
            "content": response["content"],
            "session_id": session_id
        }
    
    def process_response(self, session_id: str, answer: str) -> Dict[str, any]:
        """
        Continue la conversation après une réponse utilisateur.
        """
        session_data = load_session(session_id)
        if not session_data:
            return {
                "type": "result",
                "content": "Session non trouvée"
            }
        
        # Ajouter la réponse utilisateur
        user_msg = {
            "role": "user",
            "content": answer,
            "timestamp": datetime.now().isoformat()
        }
        session_data["messages"].append(user_msg)
        
        # Analyser et exécuter avec boucle d'agents
        # Reconstruire l'objet session pour OpenAI
        session = Session(**session_data)
        response = self._process_with_loop(session)
        
        # Mettre à jour le statut
        if response.get("type") == "question":
            session_data["status"] = "waiting_user"
        else:
            session_data["status"] = "completed"
        
        session_data["last_updated"] = datetime.now().isoformat()
        
        # Sauvegarder avec timestamp
        self._save_session_with_timestamp(session)
        save_session(session_id, session_data)
        
        return {
            "type": response.get("type", "result"),
            "content": response["content"]
        }
    
    def _process_with_loop(self, session: Session) -> Dict[str, any]:
        """
        Traite la session avec une boucle permettant plusieurs appels d'outils consécutifs.
        """
        iteration_count = 0
        
        while iteration_count < self.max_iterations:
            iteration_count += 1
            
            # Analyser avec OpenAI
            response = self._analyze_with_openai(session)
            
            if not response["success"]:
                return {
                    "type": "result",
                    "content": f"Erreur lors de l'appel à OpenAI: {response['error']}"
                }
            
            response_data = response["response"]
            
            # Si pas d'appel d'outil, c'est une réponse finale
            if not response_data["tool_calls"]:
                # Ajouter la réponse de l'assistant à la session
                assistant_msg = Message(
                    role=MessageRole.ASSISTANT,
                    content=response_data["content"] or "Je ne sais pas comment répondre à cette demande.",
                    timestamp=datetime.now()
                )
                session.messages.append(assistant_msg)
                
                return {
                    "type": "result",
                    "content": response_data["content"] or "Je ne sais pas comment répondre à cette demande."
                }
            
            # Traiter chaque appel d'outil
            for tool_call in response_data["tool_calls"]:
                function_name = tool_call["function"]["name"]
                arguments = json.loads(tool_call["function"]["arguments"])
                
                # Ajouter le message de l'assistant avec l'appel d'outil
                assistant_msg = Message(
                    role=MessageRole.ASSISTANT,
                    content=response_data["content"] or "",
                    timestamp=datetime.now(),
                    tool=function_name,
                    tool_input=arguments
                )
                session.messages.append(assistant_msg)
                
                # Exécuter l'outil
                tool_result = self._execute_tool(function_name, arguments, session)
                
                # Si c'est une question à l'utilisateur, arrêter la boucle
                if function_name == "user_question":
                    return tool_result
                
                # Ajouter le résultat de l'outil à la session
                tool_msg = Message(
                    role=MessageRole.TOOL,
                    content=json.dumps(tool_result, ensure_ascii=False),
                    timestamp=datetime.now(),
                    tool=function_name,
                    tool_output=tool_result
                )
                session.messages.append(tool_msg)
        
        # Si on atteint la limite d'itérations
        return {
            "type": "result",
            "content": f"Limite d'itérations atteinte ({self.max_iterations}). L'agent s'arrête ici."
        }
    
    def _analyze_with_openai(self, session: Session) -> Dict[str, any]:
        """
        Analyse le contenu en utilisant OpenAI et retourne la réponse brute.
        """
        if not self.openai_client:
            return {
                "success": False,
                "error": "OpenAI n'est pas configuré. Veuillez configurer l'agent avec vos clés API OpenAI."
            }
        
        # Convertir les messages de session en format OpenAI
        messages = []
        
        # Message système
        system_message = {
            "role": "system",
            "content": """Tu es un assistant IA capable d'utiliser plusieurs outils pour aider l'utilisateur.

Tu peux enchaîner plusieurs appels d'outils si nécessaire pour accomplir une tâche complexe.

Outils disponibles:
- terminal: Pour exécuter des commandes dans le terminal
- user_question: Pour poser des questions à l'utilisateur (ceci interrompt la boucle)
- add_memory: Pour ajouter des informations importantes à la mémoire permanente
- code_assistant: Pour les tâches de développement et programmation (utilise Claude Code)

Tu dois analyser la demande de l'utilisateur et décider quel outil utiliser ou répondre directement.

Si l'utilisateur demande d'exécuter une commande ou mentionne des mots-clés comme ls, cd, git, npm, python, etc., utilise l'outil terminal.
Si l'utilisateur demande du développement, de la programmation, de créer des fichiers de code, d'analyser du code, utilise code_assistant.
Si tu as besoin d'informations supplémentaires, utilise user_question.
Si l'utilisateur partage des informations importantes à retenir, utilise add_memory.

Réponds en français et sois concis et utile."""
        }
        messages.append(system_message)
        
        # Ajouter les messages de la session
        for msg in session.messages:
            if msg.role == MessageRole.SYSTEM:
                continue  # On a déjà notre message système
            
            if msg.role == MessageRole.USER:
                messages.append({
                    "role": "user",
                    "content": msg.content
                })
            elif msg.role == MessageRole.ASSISTANT:
                # Si c'est un message d'assistant avec des outils, on l'adapte pour OpenAI
                if msg.tool and msg.tool_input:
                    # Créer un appel d'outil fictif pour OpenAI
                    tool_call_content = f"J'utilise l'outil {msg.tool}"
                    if msg.content:
                        tool_call_content = msg.content
                    
                    messages.append({
                        "role": "assistant",
                        "content": tool_call_content
                    })
                else:
                    messages.append({
                        "role": "assistant",
                        "content": msg.content
                    })
            elif msg.role == MessageRole.TOOL:
                # Convertir le résultat d'outil en message utilisateur pour OpenAI
                if msg.tool_output:
                    tool_result = msg.tool_output
                    if tool_result.get("success"):
                        content = f"Résultat de l'outil {msg.tool}: {tool_result.get('output', '')}"
                    else:
                        content = f"Erreur avec l'outil {msg.tool}: {tool_result.get('error', '')}"
                else:
                    content = f"Résultat de l'outil {msg.tool}: {msg.content}"
                
                messages.append({
                    "role": "user",
                    "content": content
                })
        
        # Obtenir la réponse d'OpenAI
        tools = self.openai_client.get_tool_definitions()
        return self.openai_client.generate_response(messages, tools)
    
    def _execute_tool(self, function_name: str, arguments: Dict, session: Session) -> Dict[str, any]:
        """
        Exécute un outil spécifique avec les arguments donnés.
        """
        if function_name == "terminal":
            tool_result = run_terminal_command(arguments["command"], session.session_id)
            return tool_result
        
        elif function_name == "user_question":
            return ask_user_question(arguments["question"], session.session_id)
        
        elif function_name == "add_memory":
            tool_result = add_permanent_note(arguments["note"])
            return {
                "success": True,
                "output": "Note ajoutée à la mémoire permanente."
            }
        
        elif function_name == "code_assistant":
            task = arguments["task"]
            directory = arguments.get("directory")
            
            if directory:
                # Si un répertoire est fourni, utiliser directement Claude Code
                tool_result = start_claude_code(task, directory, session.session_id)
                return tool_result
            else:
                # Demander le répertoire à l'utilisateur
                return ask_user_question(
                    "Dans quel répertoire souhaitez-vous que je travaille pour cette tâche de développement ? (chemin absolu)",
                    session.session_id
                )
        
        else:
            return {
                "success": False,
                "error": f"Outil inconnu : {function_name}"
            }