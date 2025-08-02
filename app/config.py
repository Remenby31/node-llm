import os
from typing import Optional
from dataclasses import dataclass

PORT = 8000
MAX_TERMINAL_OUTPUT_LINES = 200
SESSIONS_DIR = "app/data/sessions"
PERMANENT_MEMORY_FILE = "app/permanent_memory.md"


@dataclass
class OpenAIConfig:
    """Configuration pour l'API OpenAI"""
    api_key: str
    model_name: str = "gpt-4o-mini"
    base_url: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.7
    
    @classmethod
    def from_env(cls) -> 'OpenAIConfig':
        """Créer la configuration depuis les variables d'environnement"""
        api_key = os.getenv('OPENAI_KEY_API')
        if not api_key:
            raise ValueError("OPENAI_KEY_API doit être définie dans les variables d'environnement")
        
        return cls(
            api_key=api_key,
            model_name=os.getenv('OPENAI_MODEL', 'gpt-4'),
            base_url=os.getenv('OPENAI_BASE_URL'),
            max_tokens=int(os.getenv('OPENAI_MAX_TOKENS', '2000')),
            temperature=float(os.getenv('OPENAI_TEMPERATURE', '0.7'))
        )
    
    @classmethod
    def create(cls, api_key: str, model_name: str = "gpt-4o-mini", base_url: Optional[str] = None) -> 'OpenAIConfig':
        """Créer une configuration avec des paramètres spécifiques"""
        return cls(
            api_key=api_key,
            model_name=model_name,
            base_url=base_url
        )


# Ensure directories exist
os.makedirs(SESSIONS_DIR, exist_ok=True)

# Create permanent memory file if it doesn't exist
if not os.path.exists(PERMANENT_MEMORY_FILE):
    with open(PERMANENT_MEMORY_FILE, 'w', encoding='utf-8') as f:
        f.write("""# Mémoire Permanente de l'Agent

Ici, tu peux stocker des informations importantes que l'agent doit retenir, pour les prochaines sessions.
""")