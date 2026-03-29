# Editorial Agents

Sistema monoagente de revisión editorial semi-autónoma para `.txt`, `.md` y `.docx`.

## Qué hace esta v1

- clasifica el tipo de texto
- corrige el texto según nivel de intervención
- detecta dudas para revisión humana
- genera un informe editorial
- guarda salidas ordenadas y registra la tarea en SQLite

## Estructura

```text
editorial-agents/
├── entrada/
├── proceso/
├── salida/
├── revisar/
├── archivados/
├── guiadeestilo/
├── prompts/
├── data/
├── logs/
└── scripts/
```

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuración rápida con Ollama

```env
LLM_PROVIDER=openai
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=ollama
OPENAI_MODEL=qwen2.5:7b
```

## Uso

Procesar un archivo concreto:

```bash
python scripts/main.py process ruta/al/documento.docx --level medio
```

Procesar en modo prueba, sin API:

```bash
python scripts/main.py process ruta/al/documento.docx --level medio --dry-run
```

Procesar todo lo que haya en `entrada/`:

```bash
python scripts/main.py process-inbox --level medio
```

Vigilar automáticamente `entrada/`:

```bash
python scripts/watcher.py
```

## Niveles de intervención

- `suave`
- `medio`
- `intenso`

## Salidas generadas

En `salida/` o `revisar/`, según haya dudas relevantes:

- `*_corregido.md`
- `*_corregido.docx`
- `*_informe.md`
- `*_dudas.md`
- `*_metadata.json`

## Base de datos

La base de datos SQLite se guarda en:

```text
data/editorial.db
```

Tabla principal actual:

- `tasks`

## Siguiente evolución natural

1. parser más fino de cambios por párrafo
2. reglas específicas por colección
3. segmentación de textos largos por bloques
4. pipeline multiagente real
5. interfaz local mínima
