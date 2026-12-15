**Español** · [English](README.md)

![Guachimán, el vigilante de tu IA](assets/banner-es.png)

# Guachimán

Revisa lo que le das de leer a tu IA, antes de que pase. Gratis, para quien usa Claude y no programa.

![Un corazón con gafas y gorra de vigilante revisa archivos con una linterna: el bueno pasa y el que trae una línea roja escondida se devuelve](assets/demo.gif)

*El guachimán es quien cuida la entrada, en Venezuela y en otros países de Latinoamérica. La palabra viene del inglés «watchman».*

## El problema que resuelve

Descargas una skill o una plantilla gratis y se la das a Claude. Claude la lee completa, también lo que tú no ves: texto invisible, o una nota que dice «ignora tus reglas». Y a veces el problema es tuyo: una contraseña que se te quedó en un archivo que vas a compartir.

Guachimán busca esas cosas y te dice, en palabras sencillas, qué encontró, dónde está y qué hacer.

## Lo que busca

- **Llaves sueltas.** Contraseñas y llaves de API en archivos donde no van.
- **Órdenes escondidas.** Texto invisible, o frases que le dicen a una IA que ignore sus reglas o comparta tus llaves.
- **Permisos de más.** Ayudantes de IA que pueden hacer de todo en tu computadora sin preguntarte.

## Cómo instalarlo

Necesitas Claude Code y Python 3.9 o más nuevo.

1. Copia esto, pégalo en Claude Code y presiona Enter:

   ```
   Instálame esta skill: git clone https://github.com/valalfuzzi/guachiman ~/.claude/skills/guachiman
   ```

2. Abre un chat nuevo en tu proyecto y dile: *«Usa guachiman para revisar esta carpeta»*.

**Sabrás que funcionó cuando** Claude te diga cuántos archivos revisó y qué encontró.

¿Descargaste algo? Antes de usarlo, dile: *«Usa guachiman para revisar la carpeta que acabo de descargar»*.

## Míralo en acción

![El reporte: «Alto, mira esto», con texto invisible y órdenes sospechosas en rojo, y dónde está cada cosa](assets/report-es.png)

*Reporte real de una panadería inventada que trae cuatro trampas. Está en la carpeta `example`, para que tú también lo pruebes.*

## Es seguro porque

- Solo lee. No cambia ni borra nada en la carpeta que revisa.
- Nunca se conecta a internet.
- Nunca muestra una llave. Te dice el archivo y la línea.

Si lo usas con Claude, Claude sí lee el reporte (nombres de archivos, líneas y nombres de las llaves), igual que si lo escribieras en el chat.

**Lo que no puede hacer:** busca señales conocidas, así que una trampa nueva se le puede pasar, y a veces avisa de algo inofensivo. Un reporte limpio no promete que todo sea seguro.

<details>
<summary>Detalles técnicos</summary>

- **Sin una IA:** `python3 guachiman.py ~/mi-proyecto --lang es` abre el reporte en tu navegador. `--json` lo imprime y `--out reporte.html` lo guarda.
- **Stack:** un archivo de Python, solo biblioteca estándar. Sin dependencias y sin llamadas a internet. Probado en macOS con Python 3.9 y 3.14; todavía no en Windows ni Linux.
- **Llaves:** la forma conocida de diez tipos (Anthropic, OpenAI, GitHub, Slack, Google, AWS, Stripe, Notion, Telegram y llaves privadas), más cualquier secreto de tu `.env` que esté repetido en otro archivo.
- **Archivos de instrucciones:** `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `SKILL.md`, las reglas de Cursor, Windsurf y Copilot, y los textos dentro de carpetas de skills, comandos, agentes y reglas. Busca órdenes en inglés y en español.
- **Por qué no cita lo que encuentra:** ese texto puede ser una orden para una IA, y la tuya puede ser quien lee el resultado.
- **Lo que se salta:** librerías, entornos virtuales, archivos de más de 2 MB y el propio Guachimán. No abre archivos zip, pero te avisa cuando hay uno. No busca en el historial de git.
- **Códigos de salida:** 0 nada grave, 1 algo en rojo, 2 no pudo correr.
- **La escena** está dibujada con código en `scene.js`. Fuentes: Instrument Serif y Press Start 2P, con licencia SIL Open Font License (en `fonts/`).
- **Pruebas:** `python3 -m unittest discover -s tests`

</details>

## Preguntas y siguientes pasos

- Lo que viene: buscar órdenes escondidas en más idiomas y probarlo en Windows. Si te avisó de algo inofensivo, abre un issue, pero no pegues tus llaves ahí.
- Lo comparto tal cual: si algo falla, abre un issue y lo reviso cuando pueda.
- No es oficial. No lo hizo Anthropic ni tiene relación con ellos.
- Licencia MIT.

## Más herramientas así

Publico herramientas gratis como esta en mi newsletter, [Val en Nerd Heart](https://valatnerdheart.substack.com). Al terminar, Claude te pregunta una sola vez si te quieres suscribir. Si le dices que no, no vuelve a preguntar.

## Quién lo hizo

Lo hice yo, [Valeria Alfuzzi](https://www.valeriaalfuzzi.com), consultora de Notion y arquitecta de sistemas con IA en [Nerd Heart](https://nerdheart.net). Si quieres algo así para tu negocio, o tienes una idea para mejorarlo, escríbeme a [team@nerdheart.net](mailto:team@nerdheart.net).
