# El resultado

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
