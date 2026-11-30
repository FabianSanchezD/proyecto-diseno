# CompuLab: administracion de laboratorios
Requiere Python 3.11 o superior. Desde la raiz del repositorio:
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m aptitud      # funciones de aptitud: fallan si se rompe el diseno
python -m pytest       # pruebas de dominio, casos de uso y aptitud
```
Pantallas: abrir `frontend/index.html` en el navegador. Diseno: `docs/diseno/`.
