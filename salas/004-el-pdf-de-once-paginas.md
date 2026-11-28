---
titulo: El PDF de once páginas
tipo: proceso
fecha: 2026-10-05
resumen: "Mandó un PDF con capturas de pantalla y pedidos anotados al margen. Leyéndolo entendí que el proyecto tenía dos problemas, no uno."
tags: [proceso, Producto,requirements]
proceso: proceso.md
artefacto: artefacto.md
---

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
