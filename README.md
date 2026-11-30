# CompuLab: administracion de laboratorios
Requiere Python 3.11+ y Node.js 20+. Desde la raiz del repositorio:
```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements-dev.txt
python -m aptitud      # funciones de aptitud: fallan si se rompe el diseno
python -m pytest       # pruebas de dominio, casos de uso y aptitud
cd frontend && npm install && npm run dev   # pantallas en http://localhost:3000
```
Diseno: `docs/diseno/`. Documento entregado: `docs/entrega/` (PDF y DOCX). Front end (Next.js + Tailwind): `frontend/README.md`.
