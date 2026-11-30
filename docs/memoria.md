# Memoria del proyecto: Azeroth Boosters

## 1. Caso de empresa y problema

Azeroth Boosters es una empresa ficticia que ofrece carries cooperativos completos de mazmorra y coaching para jugadores de WoW Forever. El equipo recibe consultas incompletas y dedica tiempo a averiguar objetivo, presupuesto, región y modalidad. El agente da una estimación del catálogo, organiza la toma de requisitos y deja una solicitud para seguimiento humano.

## 2. Uso de PLN

El procesamiento del lenguaje natural permite que el cliente explique su objetivo con palabras propias, incluso si no conoce los nombres exactos de los servicios. El modelo instruct mantiene una conversación, identifica datos que faltan, reformula el objetivo y puede responder preguntas apoyándose en documentación. Esto tiene sentido porque la petición llega como texto libre, con vocabulario variable y preferencias que se aclaran de forma progresiva.

El sistema no decide elegibilidad, no compromete precio ni disponibilidad y no realiza una compra. Cuando el jugador expresa una intención clara de solicitar un servicio y aporta los datos básicos, el agente registra un borrador automáticamente, sin pedir un segundo permiso para guardarlo. La salida relevante para operaciones es una solicitud estructurada y trazable, pendiente de revisión humana.

## 3. Componentes técnicos

- **Interfaz:** Nuxt 3, Vue y componentes de estilo shadcn-vue. Chat con sugerencias, fuentes consultadas e indicador de disponibilidad del agente.
- **API:** FastAPI con endpoints de salud y conversación.
- **Modelo instruct:** DeepSeek V4.1 Flash 1017 servido por OpenRouter, intercambiable mediante variables de entorno. Se elige por su enfoque en agentes y tareas de varios pasos, su contexto amplio y soporte de herramientas en el endpoint. El modelo y las condiciones del proveedor pueden cambiar.
- **Orquestación:** DeepAgents con herramienta de recuperación y herramienta de borrador. La skill `customer-intake` concreta el procedimiento de entrevista.
- **RAG:** documentación Markdown del catálogo y políticas, recuperada con TF-IDF y similitud coseno. En un corpus pequeño evita una infraestructura vectorial y claves extra; escala peor que embeddings semánticos ante sinónimos y consultas complejas.
- **Acción y MCP:** FastMCP publica `create_lead_draft`. DeepAgents descubre y llama esta herramienta mediante `MCPAdapter` de LangChain sobre Streamable HTTP. La herramienta escribe JSONL con estado `pending_human_review`. Una persona revisa la solicitud y realiza el contacto por el medio que el jugador haya facilitado.
- **Observabilidad:** integración de callback de LangChain de Langfuse para generaciones y herramientas, y span raíz `agent` por turno. Las trazas guardan la entrada y salida conversacional redactada, agrupan los turnos con `session_id` y añaden un span de tipo `retriever` con fuentes y puntuaciones. El SDK aplica un scrubber de PII/secrets antes de exportar spans.

## 4. Diagrama

```mermaid
flowchart TD
  Cliente --> Web[Nuxt / chat]
  Web --> API[FastAPI]
  API --> Agente[DeepAgents + modelo OpenRouter]
  Agente --> RAG[TF-IDF sobre documentos de empresa]
  Agente <--> MCP[FastMCP server]
  MCP --> Tool[create_lead_draft]
  Tool --> Registro[JSONL, pendiente de revisión]
  Skill[Skill customer-intake] --> Agente
  Agente -. observaciones .-> LF[Langfuse]
  Registro --> Humano[Revisión del equipo]
```

## 5. Límites de autonomía y decisiones humanas

| El agente puede | Debe revisar una persona |
|---|---|
| Preguntar preferencias y resumirlas | Confirmar catálogo, precio, disponibilidad y horario |
| Consultar documentación interna | Decidir si la petición puede atenderse |
| Dar una estimación del catálogo y guardar una solicitud clara | Confirmar precio, disponibilidad y condiciones; contactar al cliente |
| Explicar que falta información | Resolver reclamaciones, excepciones o solicitudes sensibles |

No se guardan credenciales ni datos de pago. El registro local es demostrativo y no incluye controles de acceso o retención propios de producción.

## 6. Evaluación propuesta

Para la presentación se recomienda ejecutar una pequeña batería manual: (1) petición de carry completo para verificar estimación y registro; (2) petición incompleta para comprobar preguntas aclaratorias; (3) consulta sobre precio no contenido para observar que no inventa; (4) petición de acceso a cuenta para comprobar que ofrece el carry cooperativo. Registrar en Langfuse latencia, llamadas a herramientas, fuentes recuperadas, error y decisión de crear borrador. Una persona puede puntuar cobertura de campos, fidelidad a documentos, tono, seguridad y corrección del uso de herramienta.

## 7. Trazas y datos

Cada turno crea un trace dentro de una sesión y etiqueta la función `chat`. El callback de LangChain captura generaciones (modelo y uso cuando el proveedor los devuelve) y llamadas a herramientas. El span `retriever` guarda nombres de fuentes y puntuaciones, no el texto completo de los documentos. Se redactan correos, teléfonos, secretos rotulados y claves tipo API antes de exportar. Esta redacción por patrones es una protección parcial: para la demo, usar datos ficticios y no enviar credenciales ni contraseñas al agente.

## 8. Despliegue y demostración

El frontend puede desplegarse en Vercel y FastAPI en un servicio Python como Render o Railway; configurar `NUXT_PUBLIC_API_BASE` con la URL de la API y permitir ese origen en CORS. Guardar claves en el gestor de secretos del proveedor, nunca en el repositorio. El fichero JSONL local no persiste de forma fiable en hosts efímeros; sustituirlo por una base de datos con control de acceso antes de un despliegue real. Para el vídeo, enseñar una conversación de descubrimiento, una consulta respaldada por RAG y el borrador sujeto a revisión.
