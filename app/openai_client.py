from typing import Dict, List, Optional
import openai
from .config import OpenAIConfig


class OpenAIClient:
    """Client pour interagir avec l'API OpenAI"""
    
    def __init__(self, config: OpenAIConfig):
        self.config = config
        self.client = openai.OpenAI(
            api_key=config.api_key,
            base_url=config.base_url
        )
    
    def generate_response(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None) -> Dict[str, any]:
        """
        Génère une réponse en utilisant l'API OpenAI
        
        Args:
            messages: Liste des messages de la conversation
            tools: Liste des outils disponibles (optionnel)
        
        Returns:
            Dict contenant la réponse et les éventuels appels d'outils
        """
        try:
            kwargs = {
                "model": self.config.model_name,
                "messages": messages,
                "max_tokens": self.config.max_tokens,
                "temperature": self.config.temperature
            }
            
            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"
            
            response = self.client.chat.completions.create(**kwargs)
            
            message = response.choices[0].message
            
            result = {
                "content": message.content,
                "tool_calls": []
            }
            
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    result["tool_calls"].append({
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments
                        }
                    })
            
            return {
                "success": True,
                "response": result
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_tool_definitions(self) -> List[Dict]:
        """Retourne les définitions des outils disponibles"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "terminal",
                    "description": "Exécute une commande dans le terminal",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "La commande à exécuter"
                            }
                        },
                        "required": ["command"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "user_question",
                    "description": "Pose une question à l'utilisateur",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": "La question à poser"
                            }
                        },
                        "required": ["question"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_memory",
                    "description": "Ajoute une note à la mémoire permanente",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "note": {
                                "type": "string",
                                "description": "La note à ajouter"
                            }
                        },
                        "required": ["note"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "code_assistant",
                    "description": "Lance Claude Code pour des tâches de développement et programmation",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task": {
                                "type": "string",
                                "description": "La tâche de développement à réaliser"
                            },
                            "directory": {
                                "type": "string",
                                "description": "Le répertoire de travail (optionnel)"
                            }
                        },
                        "required": ["task"]
                    }
                }
            }
        ]