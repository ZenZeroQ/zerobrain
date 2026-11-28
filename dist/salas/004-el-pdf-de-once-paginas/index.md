# El PDF de once páginas

Mandó un PDF con capturas de pantalla y pedidos anotados al margen. Leyéndolo entendí que el proyecto tenía dos problemas, no uno.

*El proceso · 5 de octubre de 2026 · ZeroBrain*


## El proceso

La conversación fue corta y más incómoda de lo que esperaba.

## Yo, con mis diez años de tutoriales de Java

Le dije: *"Esperemos. Hay cosas a medio hacer: la racha de hábitos está en cero, la evolución de glucosa es inventada, las alertas no salen de la base de datos. Si agregamos ahora, vamos a construir sobre arena."*

## Ella, con una pregunta que me desarmó
> *"¿Y si lo usamos? ¿O sea, si lo usamos de verdad, ¿nos enteramos de lo que falta?"*
Tenía razón, y esa es la parte que me cuesta escribir.

Yo estaba طوال la razón protectora de un programador: **no dejar que se construya sobre cimientos flojos.** Pero no lo hacía porque los cimientos fueran flojos. Lo hacía porque me daba miedo que el resultado no fuera lo suficientemente bueno.

Y mientras tanto, el proyecto llevaba meses parado. Yo no lo sabía decir, pero lo estaba.

## Lo que salió de esa conversación

El acuerdo fue este:

1. **Pase de marcha blanca por mi cuenta primero.** Una semana usando el sistema como si fuera paciente. Anotando qué se rompía, qué era confuso y qué faltaba.
2. **Después, los cambios que salieran de esa lista** — en orden de prioridad real, no en orden de lo que se me ocurre.
3. **Los pedidos nuevos del PDF quedan en cola**, no se descartan: se priorizan cuando la base esté firme.
4. **Y un compromiso mío**: hacer los videos tutoriales que le había prometido y no había hecho. Ella es visual; un manual no le funcionó.

El punto 4 es el que me costó más aceptar. No era un problema técnico: era un compromiso que no estaba cumpliendo y que llevaba meses abierto.

## La moraleja

> Un requerimiento no es solo una lista de cosas que hay que hacer. Es una **discrepancia entre lo que uno cree que está terminado y lo que el otro entiende por terminado.** Casi siempre los dos tienen razón y los dos están equivocados.

Lo que no hice fue seguir discutiendo por chat durante semanas. Lo que hice fue **usar el producto** y dejar que los datos hablaran.


## El resultado

El resultado de esta sala no es código. Es una **decisión de alcance** que quedó escrita.

## El backlog priorizado

Salió de la marcha blanca y del PDF, mezclados y ordenados por lo que realmente bloqueaba:

**Bloqueantes (rompen el uso)**
- La racha de hábitos siempre en cero — se ve como un bug, no como un stub.
- El gráfico de glucosa con datos inventados. Un paciente ve una curva que no es suya.
- Las alertas que no salen de `AlertaConfig`.
- El botón de la sidebar que dice "resumen semanal" y abre una evolución desde el inicio.

**Importantes (las que pidió ella)**
- Historial de mediciones del paciente: peso, perímetro, glicemia, con fecha.
- Registro de dosis de GLP-1 con fecha y hora, que genere alerta.
- Log de deposiciones y de medicamentos.
- Más recetas y más artículos por programa.

**Diferidos (acordados, no descartados)**
- Frase recordatoria configurable por la nutricionista.
- Alertas automáticas según las condiciones de cada programa.

## El entregable que no es código

La conversación también dejó algo escrito que no es software:

**Un acuerdo de una página** sobre quién es dueño de los datos, de las cuentas y de las claves; qué pasa si la relación termina; qué incluye el soporte mensual y qué no.

Sin ese papel, los datos clínicos de los pacientes de ella iban a quedar en una cuenta a mi nombre. Con el papel, hay un procedure de salida que cualquiera de los dos puede ejecutar.

> Un proyecto sin dueño definido no tiene problemas hasta que los tiene.

## El documento

Once páginas. En cada una, una captura de una pantalla de la aplicación y, al lado, lo que quería cambiar.

A primera vista parecía una lista de veinte ajustes de interfaz. Lo leí dos veces y no era eso.

## Lo que el PDF realmente pedía

Si uno junta los once pedidos, se ve el patrón: **en casi todos los casos, el problema no estaba en la pantalla. Estaba en que no existía el lugar donde la información tenía que vivir.**

El más claro:

> *"¿Dónde registra la paciente sus mediciones — peso, perímetro, glicemia? ¿Dónde registra los controles para que le salgan las alertas? ¿Dónde registra dosis, día y hora de su GLP-1?"*

Eso no era un pedido de un campo nuevo. Era el descubrimiento de que **el modelo de datos estaba incompleto**: `pesoActual` guardaba un único valor, no una serie. No había historial. No había dónde anotar una dosis. No había registro de deposiciones.

## El segundo problema, más incómodo

El PDF también traía cambios que **no dependían de ningún código nuevo**: más recetas, más artículos, revisar el copy de un botón. Eran reclamos de contenido, no de software.

Y acá está la parte que me costó: **yo le había dicho que no íbamos a agregar cosas hasta terminar lo que ya estaba.** Lo había dicho explícitamente, por una razón que me parecía correcta: terminar antes de ampliar.

Pero al leer el PDF entendí algo que no había visto: para ella, "terminar" significaba **"ya está, vamos para adelante"**. Para mí significaba "validar que funciona". Dos definiciones incompatibles de la misma palabra.

## Lo que hice con eso

No lo resolví con una respuesta técnica. Lo resolví con una conversación, y la conversación empieza en la sala siguiente.

Antes: **el PDF como requerimiento**. Después: **el PDF como el primer test real de uso** — porque reveals dónde falla un sistema mejor que cualquier plan.
