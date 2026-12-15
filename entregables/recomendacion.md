# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente acompaña a los empleados nuevos de Bridge SA en su primera semana: responde dudas en un chat con la documentación interna, genera el checklist de cada día en JSON y deriva a People, RRHH, IT o al manager cuando no puede responder. No atiende a participantes externos de los programas formativos, no da salarios ni datos de otros empleados y no inventa políticas que no estén documentadas.

## ¿Por qué un LLM de texto y no otra familia de modelo?

La entrada es una pregunta libre y la salida es texto o JSON redactado a partir de documentación que cambia, sin datos etiquetados: eso pide un LLM generativo de texto. Un clasificador solo asignaría categorías y un modelo de embeddings solo recuperaría documentos, sin redactar la respuesta ni adaptar el tono al perfil.

Tres partes se resuelven sin modelo: la validación y clasificación de la entrada (reglas), la selección de contexto (keywords, departamento, perfil y día) y la validación del checklist antes de devolverlo.

## Modelo recomendado para producción

`gemini-3.5-flash-lite` para el chat en tiempo real.

## Modelo alternativo (opcional)

`gemini-3.6-flash` para generar checklists. Es una tarea que no ocurre en mitad de una conversación, así que la latencia importa poco y compensa la mayor calidad. El benchmark solo midió el chat: antes de fijarlo habría que medir el cumplimiento del JSON con los dos modelos.

## Trade-off principal

Ganamos velocidad y coste: mediana de 0,8 s frente a 5,9 s y 732 tokens por consulta frente a 1.519. Perdemos calidad en los casos con matices: flash-lite ganó 3 casos de 10 y 3.6-flash ganó 7, con fidelidad 28/30 frente a 30/30. Sus fallos fueron afirmar los 26 días de vacaciones para una empleada en Portugal, no decir «no consta» ante una política inexistente y citar reglas internas del prompt.

## ¿Qué pasaría si duplicáramos el tráfico?

El consumo de tokens crece en proporción directa al volumen, así que se duplicaría. La diferencia entre modelos también: 3.6-flash consume algo más del doble por consulta. Los dos reciben el mismo prompt (unos 630 tokens) y dan respuestas de longitud similar (unos 99 tokens); la diferencia son unos 790 tokens por consulta que no son ni prompt ni respuesta visible, previsiblemente razonamiento interno del modelo.

El tamaño del prompt no crece con el tráfico ni con la base documental, porque la selección de contexto lo limita a 3 documentos y 2 FAQ. El límite real sería la cuota: la capa gratuita admite unas 5 peticiones por minuto, y 3.6-flash ya mostró saturación con el tráfico actual (un caso de 94 s y errores 503 en desarrollo). Con el doble de tráfico haría falta un plan de pago y reintentos controlados.

## Riesgo o condición

No desplegaríamos flash-lite sin corregir antes los tres defectos:

- Reforzar `validar` y `clasificar`: en el benchmark los 10 casos llegaron al modelo, incluidos el de salario y la inyección. El rechazo sin llamar al modelo no se activó.
- Ajustar el prompt para que diga «no consta» cuando la política no está documentada y para que no cite sus reglas internas.
- Repetir el caso de vacaciones en otro país de la UE.

Si tras esos cambios siguiera fallando en políticas que dependen del país, usaríamos 3.6-flash para esas consultas. El benchmark es de 10 casos y una sola ejecución: sirve para decidir el modelo por defecto, no como garantía.

## Bonus (opcional) · Resumen del historial

Hoy se descartan los turnos anteriores a los 4 últimos. Resumirlos con el propio LLM permitiría conservar el contexto de conversaciones largas con pocos tokens. A cambio habría una llamada extra por turno, con su latencia y su coste, se perdería detalle y el resumen podría arrastrar datos sensibles que el empleado mencionó antes. No lo hemos implementado: en un onboarding las conversaciones son cortas y la mejora no compensa el riesgo.
