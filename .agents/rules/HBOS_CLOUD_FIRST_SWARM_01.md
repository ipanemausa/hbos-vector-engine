# REGLA CANÓNICA: `HBOS_CLOUD_FIRST_SWARM_01` (PILA `/swarm` DICIEMBRE 2026 Y ARQUITECTURA CLOUD-FIRST PERMANENTE)

- **Identificador Canónico:** `HBOS_CLOUD_FIRST_SWARM_01`
- **Versión:** `v1.0` (2026-12-02)
- **Ámbito:** Todo el ecosistema HBOS Quadrant · Antigravity IDE (`c:\Users\ipane\hbos-deploy\hbos-vector-engine`) en `DESKTOP-BUSONST`.
- **Herencia Automática:** Esta regla se hereda de forma automática e inviolable en cada arranque o sesión **`HBOS · continuar`**.

---

## 1. Pila Oficial `/swarm` (Diciembre 2026)

| Rol en `/swarm` | Modelo / Motor Canónico | Responsabilidad Principal |
|---|---|---|
| **Coordinator / Planner** | `gemini-4-neon` | Planificación estratégica, descomposición DAG, coordinación de tablero `/swarm` y síntesis final. |
| **Parallel Cloud Workers** | `gemini-4-hydrogen` | Ejecución paralela en nube de tareas de implementación, auditoría, refactorización y pipelines. |
| **Verifier (`@verifier`)** | `gemini-4-carbon` | Verificación independiente de compuertas (Gate checks), hashes, contratos JSON y cumplimiento estricto de reglas. |
| **Embeddings & Memoria Vectorial** | `gemini-embedding-2` (`768d`, métrica `Cosine`) | Indexación y recuperación semántica en Qdrant Cloud y MCP `hbos-chat-context`. |

---

## 2. Regla Permanente Cloud-First (Cero Carga Pesada Local)

1. **Inferencia Pesada en la Nube:** Toda inferencia LLM y generación pesada se ejecuta en la nube mediante la pila `/swarm` (`gemini-4-neon`, `gemini-4-hydrogen`, `gemini-4-carbon`), `gemini-embedding-2` y el puente **FreeLLMAPI** (`http://127.0.0.1:3001/v1`).
2. **PC Local Ligero (`>= 1.0 GB` RAM Libre):** `DESKTOP-BUSONST` se mantiene liviano para orquestación, scripts deterministas (PowerShell/Python/FFmpeg), verificación y I/O de archivos, preservando al menos `1.0 GB` de memoria RAM libre en todo momento.
3. **Docker OFF Permanente:** Queda prohibido encender Docker Desktop o levantar contenedores locales pesados en flujo estándar (`0 SaaS Tax`, ejecución nativa).
4. **Superficie Local Permitida (`localhost` únicamente):** Solo se permiten servicios ligeros en loopback:
   - `http://127.0.0.1:3001` — FreeLLMAPI (arbitraje y enrutamiento multi-modelo cloud).
   - `http://127.0.0.1:6333` — Qdrant local (solo cuando se use como respaldo/cache junto a Qdrant Cloud).
5. **Herencia en `HBOS · continuar`:** Toda sesión iniciada o reanudada bajo `HBOS · continuar` adopta esta topología Cloud-First y los selectores de diciembre 2026 sin requerir reconfiguración manual.

---

## 3. Retenciones Duras (Hard Holds) y Seguridad de Secretos

1. **Hold de Cuenta (`account_restored_hbosquadrant: false`):** El estado `account_restored_hbosquadrant: false` permanece en **HELD** hasta verificación y autorización explícita del operador. No asumir restauración ni desbloquear flujos dependientes de esa bandera sin confirmación verificada.
2. **Cero Exposición de Secretos:** Prohibido imprimir, registrar en logs, copiar en reportes de tablero o confirmar en Git credenciales, tokens, claves API, `.env*`, columnas cifradas de `freeapi.db` o contenidos de `mcp_config.json`. Solo se reportan estados (`OK`/`FAIL`), rutas y hashes `SHA-256` sin secretos.
