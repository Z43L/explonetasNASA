#!/usr/bin/env python3
"""
Script de verificación de requisitos del sistema
"""

import platform
import sys
import shutil
import subprocess

def check_system_requirements():
    """Verifica que el sistema cumple con los requisitos mínimos"""
    
    print("🔍 Verificando requisitos del sistema...")
    
    # Verificar versión de Python
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 9):
        print(f"❌ Python 3.9+ requerido. Versión actual: {python_version.major}.{python_version.minor}")
        return False
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Verificar memoria disponible (sistemas Unix)
    if platform.system() != "Windows":
        try:
            result = subprocess.run(['free', '-g'], capture_output=True, text=True)
            memory_lines = result.stdout.split('\n')[1].split()
            total_memory = int(memory_lines[1])
            if total_memory < 16:
                print(f"❌ 16GB RAM requeridos. Memoria actual: {total_memory}GB")
                return False
            print(f"✅ Memoria RAM: {total_memory}GB")
        except:
            print("⚠️  No se pudo verificar la memoria RAM")
    
    # Verificar espacio en disco
    total, used, free = shutil.disk_usage("/")
    free_gb = free // (2**30)
    if free_gb < 50:
        print(f"❌ 50GB de espacio libre requeridos. Espacio actual: {free_gb}GB")
        return False
    print(f"✅ Espacio en disco: {free_gb}GB")
    
    # Verificar herramientas del sistema
    required_tools = ['docker', 'git', 'curl']
    for tool in required_tools:
        if shutil.which(tool) is None:
            print(f"❌ {tool} no encontrado en PATH")
            return False
        print(f"✅ {tool} encontrado")
    
    print("🎉 Todos los requisitos del sistema están satisfechos")
    return True

if __name__ == "__main__":
    check_system_requirements()