# PLAN-APLICACION.md

## 1. Objetivo

Construir un primer agente editorial semi-autónomo capaz de recibir textos, corregirlos con criterio editorial, generar un informe breve y señalar dudas para revisión humana.

## 2. Alcance de la primera versión

La primera versión debe poder:

- recibir un archivo de texto o `.docx`
- identificar el tipo de texto
- aplicar corrección editorial
- generar una versión corregida
- generar un informe breve de cambios
- generar una lista de dudas
- guardar el resultado de forma ordenada

La primera versión no debe intentar todavía:

- trabajar con múltiples agentes
- publicar automáticamente contenidos
- tomar decisiones estructurales profundas sin supervisión
- sustituir la revisión humana final
- integrar múltiples plataformas externas

## 3. Principio de diseño

Se construirá primero un solo agente que haga bien una sola función.
No se añadirá complejidad adicional hasta que esa función sea útil, estable y mantenible.

## 4. Tecnología elegida

### Base del sistema
- Python
- OpenClaw
- API de modelo
- SQLite
- Markdown / DOCX

### Dependencias iniciales
- python-dotenv
- openai
- anthropic
- watchdog
- python-docx
- pydantic
- markdown
- rich
- typer
- sqlalchemy

## 5. Agente a construir primero

### Nombre
Corrector editorial semi-autónomo

### Función
Recibir un texto y devolver:

- texto corregido
- informe breve
- dudas editoriales

### Debe
- respetar la voz del autor
- mejorar claridad, gramática, puntuación y fluidez
- evitar reescritura innecesaria
- señalar dudas reales

### No debe
- inventar datos o referencias
- borrar el estilo del autor
- cambiar el sentido del texto sin avisar
- cerrar cuestiones delicadas sin revisión humana

## 6. Flujo de trabajo

1. Un archivo entra en `entrada/`
2. El sistema registra la tarea
3. El sistema identifica el tipo de texto
4. El sistema aplica corrección editorial
5. El sistema genera:
- archivo corregido
- informe
- dudas
6. Si todo va bien, pasa a `salida/`
7. Si hay dudas importantes, pasa a `revisar/`

## 7. Estructura del proyecto

```text
editorial-agent/
README.md
PLAN-APLICACION.md
requirements.txt
.env

entrada/
proceso/
salida/
revisar/
archivados/

guiadeestilo/
general.md

prompts/
system_prompt.md
clasificador.md
corrector.md
informe.md
dudas.md

data/
editorial.db

logs/
agent.log

scripts/
main.py
watcher.py
classify.py
correct.py
report.py
doubts.py
storage.py
utils.py


## 8. Fases de implementación

### Fase 1 — Base

• crear estructura de carpetas
• crear requirements.txt
• crear .env.example
• crear guía de estilo general
• crear prompt principal del agente

### Fase 2 — Procesamiento mínimo

• leer archivos
• enviar texto al modelo
• devolver texto corregido

### Fase 3 — Salidas útiles

• generar informe breve
• generar lista de dudas
• guardar archivos de salida

### Fase 4 — Estado interno

• registrar tareas en SQLite
• guardar estado, fechas y rutas de salida

### Fase 5 — Automatización básica

• vigilar entrada/
• mover tareas por carpetas según estado

## 9. Definición de terminado de la v1

La versión 1 estará terminada cuando:

• procese un .docx real
• produzca una corrección útil
• produzca un informe breve claro
• produzca dudas razonables
• guarde todo ordenadamente
• pueda usarse sin tocar código en cada ejecución

## 10. Regla de evolución

No se añadirá:

• multiagente
• integraciones externas complejas
• RAG avanzado
• interfaz web

hasta que la v1 funcione bien con textos reales.