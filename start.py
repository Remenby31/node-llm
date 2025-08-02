#!/usr/bin/env python3
"""
Script de démarrage pour l'agent Node LLM
"""
import uvicorn
from app.config import PORT

if __name__ == "__main__":
    print(f"🚀 Démarrage de l'agent Node LLM sur le port {PORT}")
    print(f"📖 Documentation disponible sur: http://localhost:{PORT}/docs")
    print(f"🔍 Interface alternative sur: http://localhost:{PORT}/redoc")
    print(f"❤️  Health check sur: http://localhost:{PORT}/health")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=PORT,
        reload=True,
        log_level="info"
    )