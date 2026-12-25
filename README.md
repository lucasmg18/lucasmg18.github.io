# Web de Lucas Martín García

Abre index.html en tu navegador. Cada sección del menú tiene su propio archivo HTML. La versión en inglés está en la carpeta `en`.

## Actualizar un texto

Edita o duplica una ficha JSON en `contenido` y ejecuta `py generar.py` desde esta carpeta. Los campos son:

- `titulo`, `detalle` y `texto`: lo que se lee en la ficha.
- `fecha`: `AAAA-MM`, o `actual` si sigue en curso. Los cronogramas se ordenan con ella, siempre con lo más reciente arriba.
- `enlaces`: texto y dirección `https://` de cada enlace.
- `descripcion` y `bibtex`: solo en publicaciones. En ellas, `texto` contiene los autores.
- `cronograma`: con `false`, la ficha no aparece en la página Trayectoria.

En asignaturas, tfg, entrenamiento, proyectos, apps y otros, `fecha` solo sirve para ordenar: el valor más alto sale primero.

### Inglés

`contenido/en.json` guarda la traducción de cada ficha con su ruta como clave, por ejemplo `empleo/11`. Si añades una ficha, añade también su traducción. `enlaces` es la lista de textos en el mismo orden que en la ficha. Si falta algo, `generar.py` avisa. Los títulos de sección están en `generar.py` y los mensajes interactivos en `web.js`.

## Archivos

- `portada.html` y `portada.en.html`: presentación y demostración interactiva de la página de inicio.
- `plantilla.html`: cabecera y pie.
- `estilo.css` y `web.js`: diseño e interacción.
- `fuentes`: tipografías Bricolage Grotesque y Atkinson Hyperlegible Next, con sus licencias.

GitHub Pages puede servir main desde /(root). Sube las páginas generadas junto con las fichas.
