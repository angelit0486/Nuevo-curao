# SERIE "MITOS Y VERDADES": ganchos A/B/C y captions
Skills: hook-engineering → social-copywriter → instagram-seo
Los videos están en `videos/` y sus guiones editables en `videos/configs/*.json`. Para cambiar un gancho, edita `"hook"` en el JSON y vuelve a renderizar:
`cd content-agency/automation && python3 render_reel_lista.py ../clientes/alien-demon-accesorios/videos/R03_dependencia.mp4 ../clientes/alien-demon-accesorios/videos/configs/R03_dependencia.json`

**Cómo probar los ganchos:** publica la variante A. Cuatro semanas después, vuelve a subir el mismo contenido con la variante B, el mismo día y a la misma hora. Gana la que tenga más retención a 3 s y más envíos por alcance. Para declarar una ganadora hacen falta al menos 1,000 reproducciones por variante.

| Reel | Duración | A (renderizado) | B | C | Mecanismo A / B / C |
|---|---|---|---|---|---|
| R01 Glaucoma | 20 s | "¿Cura el GLAUCOMA?" | "El mito médico más repetido… y es falso" | "Tu tío dice que cura el glaucoma. Veamos." | Pregunta / Contraste / Identificación |
| R02 Wax | 32 s | "4 mitos del WAX" | "“Es más puro.” Error #1" | "Lo que nadie te dice del wax" | Especificidad / Error / Curiosidad |
| R03 Dependencia | 26 s | "“Yo lo dejo CUANDO QUIERA”" | "¿Genera dependencia? La ciencia responde" | "3 frases que dice quien ya no lo controla" | Identificación (cita) / Pregunta / Curiosidad |
| R04 La ley | 32 s | "“Ya es legal EN MÉXICO”" | "¿Con permiso de COFEPRIS puedes vender? NO." | "4 mitos que te pueden meter en problemas" | Mito citado / Contraste / Pérdida |
| R05 Juego médico | 32 s | "¿Mito o verdad? ADIVINA" | "Solo 1 de cada 4 de estas es mito… ¿o no?" | "Si adivinas las 4, sabes más que tu grupo" | Juego / Curiosidad / Reto |

## Captions (primera línea = gancho; un solo CTA)

**R03 · Dependencia**
> "Yo lo dejo cuando quiera." ¿Seguro? 
> La ciencia encontró evidencia sustancial: usar con más frecuencia y empezar más joven aumentan el riesgo de uso problemático.
> Envíaselo a quien dice que lo deja cuando quiera.
> Fuentes: NASEM 2017 (conclusiones 13-1 y 13-2j); NIDA 2024.
> Contenido informativo para adultos. No es consejo médico ni invitación al consumo.
> #mitosyverdades #saludmental #cienciaexplicada

**R04 · La ley en México**
> "Ya es legal en México." No exactamente.
> 4 mitos sobre el permiso de COFEPRIS que te pueden meter en problemas, con fuentes oficiales.
> Guárdalo y compártelo con tu grupo.
> Fuentes: SCJN (RI 13/2025); EFE 11/09/2026.
> Contenido informativo para adultos. No es asesoría legal.
> #leyesmexico #cofepris #mitosyverdades

**R05 · ¿Mito o verdad? (médico)**
> ¿Cuántas adivinas? 4 frases sobre cannabis medicinal: unas son mito y otras verdad.
> Comenta tu resultado: 0/4, 2/4 o 4/4.
> Fuentes: NASEM 2017 (4-1, 4-3, 4-18); Piomelli et al. 2017.
> Contenido informativo para adultos. No es consejo médico. Consulta a tu médico.
> #mitooverdad #saludinformada #cienciaexplicada

## Historias de apoyo (1 por Reel)
- R03: encuesta "¿El cannabis genera dependencia? Sí / No", y al día siguiente la respuesta con el Reel.
- R04: quiz "¿Con permiso de COFEPRIS se puede vender? Sí / No / Solo a amigos" (respuesta correcta: No).
- R05: slider "¿Qué tanto sabes de cannabis medicinal?" y luego el Reel.

## Antes de publicar
- [ ] Ganchos y datos coinciden con el banco de datos (doc 00).
- [ ] La fuente aparece en el video y en el caption.
- [ ] R05 es de tema médico, así que no lleva CTA hacia la tienda.
- [ ] Aprobado por: ______ · Fecha: ______
