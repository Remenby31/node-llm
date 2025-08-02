import os
from typing import Dict
from ..config import PERMANENT_MEMORY_FILE

def read_permanent_memory() -> str:
    """
    Lit permanent_memory.md
    """
    if os.path.exists(PERMANENT_MEMORY_FILE):
        with open(PERMANENT_MEMORY_FILE, 'r', encoding='utf-8') as f:
            return f.read()
    return ""

def add_permanent_note(note: str, category: str = "Notes") -> Dict[str, any]:
    """
    Ajoute une note dans permanent_memory.md sous la bonne section.
    Crée la section si elle n'existe pas.
    """
    try:
        # Lire le contenu existant
        content = read_permanent_memory()
        
        # Chercher la section
        section_header = f"## {category}"
        
        if section_header in content:
            # Ajouter à la section existante
            lines = content.split('\n')
            section_index = -1
            
            for i, line in enumerate(lines):
                if line.strip() == section_header:
                    section_index = i
                    break
            
            if section_index != -1:
                # Trouver la fin de la section (prochaine section ou fin de fichier)
                insert_index = section_index + 1
                for i in range(section_index + 1, len(lines)):
                    if lines[i].startswith('## ') and lines[i].strip() != section_header:
                        insert_index = i
                        break
                    insert_index = i + 1
                
                # Insérer la note
                lines.insert(insert_index, f"- {note}")
                content = '\n'.join(lines)
        else:
            # Créer une nouvelle section
            content += f"\n\n{section_header}\n- {note}"
        
        # Sauvegarder
        with open(PERMANENT_MEMORY_FILE, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "success": True,
            "output": f"Note ajoutée dans la section '{category}'",
            "error": ""
        }
        
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": f"Erreur lors de l'ajout de la note : {str(e)}"
        }