import os
from typing import Optional

# Path to the memory directory (project_root/memory)
# Assuming this file is in project_root/player-anthropic-python/src/
# So we go up two levels to get to project root, then into 'memory'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MEMORY_DIR = os.path.join(BASE_DIR, "memory")

def ensure_memory_dir():
    if not os.path.exists(MEMORY_DIR):
        os.makedirs(MEMORY_DIR, exist_ok=True)

def get_full_path(relative_path: str) -> str:
    clean_path = relative_path.lstrip("/")
    return os.path.join(MEMORY_DIR, clean_path)

def list_files_recursive(dir_path: str, prefix: str = "") -> list[str]:
    files = []
    if not os.path.exists(dir_path):
        return files
    
    for entry in os.scandir(dir_path):
        relative_path = f"{prefix}/{entry.name}" if prefix else entry.name
        if entry.is_dir():
            files.extend(list_files_recursive(entry.path, relative_path))
        else:
            files.append(relative_path)
    return files

def view(path: str) -> str:
    ensure_memory_dir()
    
    if not path or path == "/":
        files = list_files_recursive(MEMORY_DIR)
        if not files:
            return "Memory directory is empty. No game learnings stored yet."
        return "Memory files:\n" + "\n".join(f"/{f}" for f in files)
    
    full_path = get_full_path(path)
    
    if os.path.isdir(full_path):
        files = list_files_recursive(full_path)
        if not files:
            return f"Directory {path} is empty."
        return f"Contents of {path}:\n" + "\n".join(f"/{f}" for f in files)
    
    if os.path.exists(full_path):
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
            
    return f"Error: File not found: {path}"

def create(path: str, content: str) -> str:
    if not path:
        return "Error: Path is required for create command"
        
    full_path = get_full_path(path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    print(f"Memory: Created {path}")
    return f"Successfully created file: {path}"

def str_replace(path: str, old_str: str, new_str: str) -> str:
    if not path:
        return "Error: Path is required for str_replace command"
        
    full_path = get_full_path(path)
    
    if not os.path.exists(full_path):
        return f"Error: File not found: {path}"
        
    with open(full_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    if old_str and old_str not in content:
        return f"Error: String not found in file: \"{old_str}\""
        
    if old_str:
        new_content = content.replace(old_str, new_str)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"Memory: Updated {path}")
        
    return f"Successfully replaced text in: {path}"

def insert(path: str, insert_line: int, insert_text: str) -> str:
    if not path:
        return "Error: Path is required for insert command"
        
    full_path = get_full_path(path)
    
    if not os.path.exists(full_path):
        return f"Error: File not found: {path}"
        
    with open(full_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    lines = content.splitlines()
    
    if insert_line < 0 or insert_line > len(lines):
        return f"Error: Invalid line number: {insert_line}"
        
    lines.insert(insert_line, insert_text)
    
    with open(full_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
        
    print(f"Memory: Inserted into {path}")
    return f"Successfully inserted text at line {insert_line} in: {path}"
