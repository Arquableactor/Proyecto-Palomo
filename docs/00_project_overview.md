# 00 · Visión general del proyecto

## ¿Qué es Proyecto Palomo?

**Proyecto Palomo** es una *pet* interactiva de escritorio para Linux
(inicialmente Ubuntu 24.04 LTS). Es una mini paloma 2D que flota sobre
la pantalla y funciona como una especie de **cursor visual inteligente**:
un "segundo cursor" parecido conceptualmente al que se ve en
herramientas como AnyDesk, pero con una diferencia fundamental.

> **Palomo NO controla el mouse real ni hace clics.**

Palomo solo observa y se mueve visualmente. Nunca toma el control del
sistema.

## ¿Qué problema busca resolver?

A largo plazo, Palomo quiere ser una **mascota/asistente visual** capaz
de ayudar al usuario a:

- entender errores en pantalla,
- señalar partes concretas de la interfaz,
- explicar problemas,
- y guiar soluciones paso a paso.

Todo de forma visual y no intrusiva, como una compañía amable en el
escritorio.

## ¿Qué puede hacer en la v0.1?

La v0.1 construye **solo la base visual y estructural**:

- aparecer como una pet flotante sobre la pantalla;
- estar **desactivada por defecto** y activarse manualmente;
- moverse suavemente por la pantalla;
- seguir el cursor real **solo si el usuario lo activa** (sin taparlo);
- posarse en varias **zonas estándar** de la pantalla;
- todo ello **sin hacer clics ni controlar el mouse**.

## ¿Qué hará en futuras versiones?

Fuera del alcance de la v0.1, pero previsto en la arquitectura:

- resaltar zonas de la pantalla;
- ayudar visualmente al usuario;
- escribir texto **solo con permiso explícito**;
- conectarse a IA local o externa (Ollama, OpenAI, etc.);
- OCR y análisis de pantalla.

Nada de esto está implementado todavía.

## Equipo

Este proyecto lo desarrollan dos personas:

- **Joshua**
- **Deivy**

Por eso la estructura y la documentación buscan ser claras y fáciles de
entender para ambos. Todo se versiona en GitHub (ver
[08_git_workflow.md](08_git_workflow.md)).
