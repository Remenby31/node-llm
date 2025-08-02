from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .models import TaskRequest, ResponseRequest, TaskResponse, Session, SessionSummary
from .agent import LLMAgent
from .tools.context import load_session, get_all_sessions
from .config import PORT, OpenAIConfig

app = FastAPI(
    title="Node LLM Agent",
    description="Agent LLM avec outils pour l'exécution de tâches",
    version="1.0.0"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modèle pour la configuration OpenAI
class OpenAIConfigRequest(BaseModel):
    model_config = {"protected_namespaces": ()}
    
    api_key: str
    model_name: str = "gpt-4"
    base_url: str = None

# Instance de l'agent (sera créé sans configuration par défaut)
agent = None

def get_agent():
    """Récupère l'agent ou lève une erreur si non configuré"""
    global agent
    if agent is None:
        try:
            agent = LLMAgent()
        except ValueError:
            raise HTTPException(
                status_code=400, 
                detail="Agent non configuré. Utilisez POST /configure/openai pour configurer OpenAI."
            )
    return agent

@app.post("/task", response_model=TaskResponse)
async def create_task(request: TaskRequest):
    """
    Endpoint 1: POST /task
    Crée une nouvelle session et traite la tâche avec l'agent.
    """
    try:
        current_agent = get_agent()
        result = current_agent.process_task(request.task)
        return TaskResponse(
            type=result["type"],
            content=result["content"],
            session_id=result["session_id"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du traitement de la tâche: {str(e)}")

@app.post("/respond/{session_id}")
async def respond_to_session(session_id: str, request: ResponseRequest):
    """
    Endpoint 2: POST /respond/{session_id}
    Continue la conversation après une question de l'agent.
    """
    try:
        current_agent = get_agent()
        result = current_agent.process_response(session_id, request.answer)
        return {
            "type": result["type"],
            "content": result["content"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du traitement de la réponse: {str(e)}")

@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """
    Endpoint 3: GET /session/{session_id}
    Retourne tous les messages d'une session.
    """
    try:
        session_data = load_session(session_id)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session non trouvée")
        
        return {
            "session_id": session_data["session_id"],
            "messages": session_data["messages"],
            "status": session_data["status"],
            "created_at": session_data.get("created_at"),
            "last_updated": session_data.get("last_updated")
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération de la session: {str(e)}")

@app.get("/sessions")
async def get_all_sessions_endpoint():
    """
    Endpoint 4: GET /sessions
    Liste toutes les sessions existantes.
    """
    try:
        sessions = get_all_sessions()
        return sessions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des sessions: {str(e)}")

@app.get("/task/{session_id}/progress")
async def get_task_progress(session_id: str):
    """
    Endpoint 5: GET /task/{session_id}/progress
    Alias pour le suivi temps réel (identique à GET /session/{session_id}).
    """
    return await get_session(session_id)

@app.get("/")
async def root():
    """
    Endpoint racine avec informations sur l'API.
    """
    return {
        "message": "Node LLM Agent API",
        "version": "1.0.0",
        "endpoints": {
            "POST /task": "Créer une nouvelle tâche",
            "POST /respond/{session_id}": "Répondre à une question",
            "GET /session/{session_id}": "Récupérer une session",
            "GET /sessions": "Lister toutes les sessions",
            "GET /task/{session_id}/progress": "Suivi temps réel",
            "POST /configure/openai": "Configurer l'agent avec OpenAI",
            "GET /configure/status": "Statut de la configuration actuelle"
        }
    }

@app.post("/configure/openai")
async def configure_openai(config: OpenAIConfigRequest):
    """
    Endpoint pour configurer l'agent avec OpenAI.
    """
    try:
        global agent
        openai_config = OpenAIConfig.create(
            api_key=config.api_key,
            model_name=config.model_name,
            base_url=config.base_url
        )
        agent = LLMAgent(openai_config)
        return {
            "status": "success",
            "message": f"Agent configuré avec OpenAI (modèle: {config.model_name})",
            "model": config.model_name,
            "base_url": config.base_url
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la configuration OpenAI: {str(e)}")

@app.get("/configure/status")
async def get_configuration_status():
    """
    Retourne le statut de la configuration actuelle.
    """
    if agent and agent.openai_client:
        return {
            "provider": "openai",
            "model": agent.openai_client.config.model_name,
            "base_url": agent.openai_client.config.base_url,
            "configured": True
        }
    else:
        return {
            "provider": "none",
            "configured": False,
            "message": "Agent non configuré. Utilisez POST /configure/openai."
        }

@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy", "message": "Agent LLM opérationnel"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)