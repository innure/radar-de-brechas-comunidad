# Cómo enviar una propuesta

Para participar sin usar Git, [abre un formulario](https://github.com/innure/radar-de-brechas-comunidad/issues/new/choose). Puedes escribir en español. Usa ejemplos ficticios para explicar una mejora.

## Pull requests

1. Crea un fork y una rama a partir de la última versión de main. Busca antes propuestas similares.
2. Añade un archivo por propuesta. Usa entre dos y 61 caracteres para el nombre antes de la extensión, empieza por una letra y utiliza solo letras minúsculas sin tildes, números y guiones.
3. Comprueba los archivos localmente, revisa el diff y abre la PR contra main. Si la base cambia, actualiza tu rama antes de repetir la comprobación.

### Incidente o corrección

Copia [el ejemplo de aviso](ejemplos/aviso.json) en `avisos/entidad-aviso.json`. También puedes partir del JSON que descarga el portal al pulsar «Informar de una brecha» o «Proponer una corrección». Revisa su contenido antes de compartirlo.

- Mantén `version` en 1. Escribe el nombre público en `entidad` (2–85 caracteres).
- En `caso`, pon el identificador de la ficha si es una corrección. Para una ficha nueva, deja la cadena vacía.
- En `url`, incluye el enlace HTTPS al comunicado o a la noticia. Debe ser directo y no tener parámetros, fragmentos o identificadores personales.
- En `comentario` (hasta 380 caracteres), señala qué se sabe, la fecha de la fuente y las fechas del hecho y de su detección si se conocen. Indica si se trata de una hipótesis o de un desmentido.

Si una URL pública contiene un número de artículo largo y el filtro la rechaza, usa el formulario de aviso y explica de qué publicación se trata. No manipules el enlace ni uses acortadores. Los canales de contacto y la identidad de la entidad se verifican aparte.

### Mejoras de la web

Copia [el ejemplo de mejora](ejemplos/mejora.json) en `mejoras/idea-buscador.json`. Mantén `version` en 1, indica un título breve (5–85 caracteres) y describe el problema y la propuesta (10–380 caracteres cada uno). Por ejemplo, cómo distinguir una rectificación en los resultados del buscador. Las propuestas de diseño, accesibilidad y funcionalidades se reciben en texto, sin subir archivos ejecutables.

### Comprobación local

Con Python 3.10 o posterior, ejecuta desde la raíz la orden correspondiente al archivo nuevo.

```sh
python3 -IB tools/validar.py avisos/entidad-aviso.json
python3 -IB tools/validar.py mejoras/idea-buscador.json
```

Cada PR de la comunidad admite de uno a cinco JSON nuevos de hasta 8 KiB por archivo. Usa UTF-8 y las claves de los ejemplos, sin duplicarlas. No borres ni sustituyas propuestas anteriores. Para rectificar, añade una propuesta y enlaza la anterior en la descripción de la PR.

El control automático lee objetos Git con el validador de la rama base, sin ejecutar el código aportado ni visitar las URL. Comprueba formato, rutas, duplicados dentro del lote y algunos indicios de datos personales. El filtro puede equivocarse y no protege lo que ya hayas compartido en GitHub. Revisa también título, nombre de archivo, descripción, commits y datos públicos de tu perfil antes de enviar.

La revisión editorial comprueba el comunicado original o la noticia, las fechas, la atribución, los posibles duplicados y las rectificaciones. Puede pedir aclaraciones o rechazar una propuesta. Las mejoras se valoran por separado y las solicitudes personales se dirigen a la entidad correspondiente.
