from typing import Dict

def ask_user_question(question: str, session_id: str) -> Dict[str, any]:
    """
    Met la session en statut "waiting_user" et retourne une question.
    """
    return {
        "type": "question",
        "content": question,
        "session_status": "waiting_user"
    }