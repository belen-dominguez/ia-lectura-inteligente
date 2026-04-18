# ai-lectura-inteligente

Asistente de lectura con IA que guía reflexiones sobre libros mediante conversación. No da respuestas — hace preguntas para que llegues a tus propias conclusiones. Todo queda guardado en Supabase para futuras referencias.

---

## Stack

- **Python** — lenguaje principal
- **LangChain** — framework para interactuar con el LLM
- **OpenAI** — modelo `gpt-4o-mini` para conversación, `text-embedding-3-small` para embeddings
- **Supabase** — base de datos PostgreSQL + pgvector para búsqueda semántica
- **LangSmith** — observabilidad: tokens, costo, latencia, prompts
- **uv** — manejo de dependencias y entorno virtual

---

## Estructura

```
ai_lectura_inteligente/
├── src/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── pipeline.py          ← orquesta el flujo completo
│   │   ├── book_detector.py     ← detecta título y autor del input
│   │   ├── conversation.py      ← loop de preguntas y respuestas
│   │   └── summary.py           ← genera y guarda el resumen final
│   ├── db/
│   │   ├── __init__.py
│   │   └── database.py          ← toda la comunicación con Supabase
│   ├── shared/
│   │   ├── __init__.py
│   │   ├── clients.py           ← clientes de OpenAI (llm + embeddings)
│   │   ├── config.py            ← carga config.yaml y variables de entorno
│   │   ├── embeddings.py        ← genera embeddings
│   │   ├── load_prompts.py      ← carga archivos de prompts
│   │   ├── logger.py            ← logger con colores
│   │   └── models.py            ← dataclasses (Author, Book, Quote, etc)
│   └── main.py                  ← punto de entrada
├── prompts/
│   ├── system_prompt.txt        ← comportamiento del asistente
│   ├── summary_template.txt     ← template para el resumen final
│   ├── detect_book.txt          ← detecta si el usuario mencionó un libro
│   └── fetch_metadata.txt       ← busca metadatos del libro
├── tests/
│   ├── __init__.py
│   └── test_database.py         ← tests de conexión y operaciones en Supabase
├── logs/                        ← generado automáticamente, no va a git
├── .env                         ← credenciales secretas, no va a git
├── .gitignore
├── config.yaml                  ← configuración del proyecto
├── pyproject.toml               ← dependencias
└── README.md
```

---

## Configuración

### 1. Clonar e instalar dependencias

```bash
git clone <repo>
cd ai_lectura_inteligente
uv sync
```

### 2. Configurar variables de entorno

Crear un archivo `.env` en la raíz:

```bash
# OpenAI
OPENAI_API_KEY=tu_clave_aqui

# Supabase
SUPABASE_URL=https://tuprojectid.supabase.co
SUPABASE_KEY=tu_clave_anon_aqui

# LangSmith
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=tu_clave_aqui
LANGCHAIN_PROJECT=ai-lectura-inteligente
```

### 3. Configurar parámetros del proyecto

Editar `config.yaml`:

```yaml
openai:
  model: gpt-4o-mini
  embedding_model: text-embedding-3-small
  temperature: 0.7
  max_tokens: 1000

supabase:
  table_authors: authors
  table_books: books
  table_quotes: quotes
  table_sessions: analysis_sessions
  table_memory: chat_memory

agent:
  language: es-AR
  max_exchanges_before_summary: 5
```

---

## Base de datos

El schema vive en Supabase. Tablas principales:

| Tabla               | Descripción                                     |
| ------------------- | ----------------------------------------------- |
| `authors`           | Autores con bio                                 |
| `books`             | Libros con resumen y embedding del resumen      |
| `quotes`            | Citas con embedding semántico                   |
| `analysis_sessions` | Intercambios de cada conversación con embedding |
| `chat_memory`       | Memoria de conversación                         |

---

## Scripts

### Correr la aplicación

```bash
uv run src/main.py
```

### Correr los tests

```bash
uv run pytest tests/ -v
```

---

## Flujo de conversación

```
Vos: "terminé La jornada de la mujer de Federici"
    → detecta título y autor
    → busca metadatos (año, género, bio)
    → crea autor y libro en Supabase si no existen
    → arranca conversación guiada
    → guarda cada intercambio en analysis_sessions
    → después de 5 intercambios propone resumen
    → genera resumen + embedding y guarda en books
```

---

## Logs

Los logs se guardan en `logs/` con un archivo por día (`YYYY-MM-DD.log`). En consola aparecen con colores:

- 🟢 `INFO` — operaciones normales
- 🟡 `WARNING` — algo inesperado pero no crítico
- 🔴 `ERROR` — algo falló
