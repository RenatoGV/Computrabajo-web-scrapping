# `computrabajo.py`

Este módulo consulta Computrabajo Perú y devuelve una lista de ofertas que coinciden con los filtros. Primero abre las páginas de resultados y lee sus tarjetas. Luego visita las publicaciones individuales para obtener la descripción y comprobar si cada oferta coincide.

Una **tarjeta** es el bloque que resume una oferta en el listado. El **HTML** es el texto con etiquetas que describe la estructura de una página web. `requests` descarga ese HTML y `BeautifulSoup` lo organiza de forma que Python pueda encontrar elementos como títulos y enlaces.

## Constantes y nombres que se repiten

| Nombre | Significado |
| --- | --- |
| `URL` | Dirección de búsqueda que el proyecto usa como punto de partida para `software`. El código también usa esa dirección para obtener el dominio. |
| `HEADERS` | Diccionario de encabezados que acompaña las solicitudes. `User-Agent` identifica el tipo de navegador, `Accept-Language` indica la preferencia de idioma y `Referer` indica la dirección de referencia. |
| `session` | Sesión de `requests` que permite reutilizar conexiones y conservar cookies entre solicitudes. |
| `respuesta` | Resultado de una solicitud web. `respuesta.text` contiene el HTML y `respuesta.url` indica la dirección final, incluso si hubo una redirección. |
| `soup` | Nombre habitual para el objeto `BeautifulSoup` que representa el HTML ya interpretado. |
| `box` | Bloque de HTML de una tarjeta. Es el punto de partida para buscar sus datos. |

`select()` devuelve todos los elementos que coinciden con un selector CSS y `select_one()` devuelve el primero o `None`. Por ejemplo, `h2 a` busca un enlace `<a>` dentro de un título `<h2>`. `get_text(" ", strip=True)` extrae el texto, separa sus partes con espacios y limpia los espacios en los extremos de cada parte. Las anotaciones `str`, `dict` y `list[dict]` indican texto, un diccionario y una lista de diccionarios. `dict | None` indica que el resultado puede ser un diccionario o el valor `None`.

## `slug(texto)`

Convierte el texto de un puesto o departamento en un fragmento que se puede insertar en la ruta de una URL. Un *slug* es un texto corto que identifica algo en esa ruta, como `analisis-de-datos`.

1. `normalizar()`, importada de `filters.py`, pasa el texto a minúsculas, quita tildes y ajusta los espacios.
2. El primer `re.sub()` elimina los caracteres que quedan fuera de las letras `a` a `z`, los dígitos, los espacios y los guiones. `re.sub()` busca un patrón de texto y lo reemplaza.
3. El segundo `re.sub()` cambia cada grupo de espacios o guiones por un solo guion. `strip("-")` quita los guiones de los extremos.

```python
from computrabajo import slug

print(slug("  Análisis -- de Datos!  "))  # analisis-de-datos
print(slug("  Áncash  "))                 # ancash
```

## `construir_url(puesto, ubicacion, modalidad)`

Arma la dirección de la primera página de resultados. `puesto_slug` es el puesto preparado por `slug()`. Si `puesto` es `""`, la expresión `puesto or "software"` usa `"software"`. Para ese puesto se parte de `URL`. Para otros puestos se extrae el `dominio` y se construye la ruta `/trabajo-de-<puesto>`.

Si se proporciona una ubicación, añade `-en-<ubicacion>`. Para `remoto` o `teletrabajo` agrega `-en-remoto`. Para `hibrido` o `presencial y remoto` agrega `-hibrido`. La opción `presencial` se comprueba más adelante al filtrar las ofertas.

```python
from computrabajo import construir_url

print(construir_url("Análisis de datos", "Lima", "Remoto"))
# https://pe.computrabajo.com/trabajo-de-analisis-de-datos-en-lima-en-remoto

print(construir_url("", "", ""))
# https://pe.computrabajo.com/trabajo-de-software
```

Construir la URL solo prepara un texto. La descarga ocurre cuando `scrapear_ofertas()` solicita esa dirección.

## `extraer_modalidad(box)`

Intenta identificar la modalidad a partir de las etiquetas `span` de la tarjeta que tienen las clases CSS `dIB` y `mr10`. `etiqueta` es el elemento HTML leído en cada vuelta del `for`. Su contenido se normaliza antes de buscar palabras.

| Lo que encuentra en una misma etiqueta | Valor que devuelve |
| --- | --- |
| `remoto` o `teletrabajo`, junto con `presencial` o `hibrido` | `"Presencial y remoto"` |
| `remoto` o `teletrabajo` por sí solo | `"Remoto"` |
| El recorrido termina sin detectar ninguna de esas combinaciones | `"Presencial"` |

`"Presencial"` es el valor por defecto. Una etiqueta con solo `"Híbrido"` también acaba en ese valor, porque el código primero busca `remoto` o `teletrabajo`.

```python
from bs4 import BeautifulSoup
from computrabajo import extraer_modalidad

html = '<article><span class="dIB mr10">Presencial y remoto</span></article>'
tarjeta = BeautifulSoup(html, "html.parser").select_one("article")
print(extraer_modalidad(tarjeta))  # Presencial y remoto
```

## `buscar_descripcion_jsonld(dato)`

Busca la primera descripción disponible en un objeto que represente una oferta de trabajo. **JSON-LD** es un formato que algunas páginas incluyen dentro de su HTML para describir datos como el tipo de publicación. Aquí interesa `"@type"` con el valor `"JobPosting"` y el campo `"description"` con el contenido de la oferta.

`dato` puede ser una lista, un diccionario u otro valor. Si es una lista, la función llama a `buscar_descripcion_jsonld()` para cada `elemento`. Si es un diccionario, comprueba primero su tipo y su descripción. `tipo` se convierte en una lista cuando llega como texto, de modo que la misma condición funcione para `"JobPosting"` y para `["JobPosting"]`. Si el diccionario actual no proporciona una descripción, la función revisa cada `valor` de ese diccionario. Cuando todas las búsquedas terminan sin resultado, devuelve `""`.

Una función que se llama a sí misma usa **recursión**. Cada llamada examina una parte más pequeña de los datos. Un texto, un número o una lista vacía puede terminar esa exploración sin encontrar nada. En este ejemplo, `@graph` agrupa varios objetos.

```python
from computrabajo import buscar_descripcion_jsonld

dato = {
    "@graph": [
        {"@type": "Organization", "name": "Empresa Demo"},
        {"@type": ["JobPosting"], "description": "Se requiere Python."},
    ]
}

print(buscar_descripcion_jsonld(dato))  # Se requiere Python.
print(buscar_descripcion_jsonld({}))    # Imprime una línea vacía
```

## `extraer_descripcion(session, url)`

Descarga la página individual de una oferta y devuelve su descripción como texto. `session.get()` hace la solicitud con `HEADERS` y `timeout=20`, expresado en segundos. `raise_for_status()` produce una excepción si el servidor responde con un error HTTP, como un 404.

1. Busca etiquetas `<script>` de tipo `application/ld+json`. En este contexto, `script` es la etiqueta que contiene los datos de la publicación.
2. `json.loads()` convierte el contenido de cada etiqueta en valores de Python. Si el contenido no se puede interpretar como JSON, `continue` pasa a la siguiente etiqueta.
3. Llama a `buscar_descripcion_jsonld()`. Si encuentra una descripción, la pasa por `BeautifulSoup` para extraer su texto. Por ejemplo, `<p>Se requiere <b>Python</b></p>` se convierte en `"Se requiere Python"`.
4. Si el JSON-LD no aporta la descripción, busca el primer elemento HTML que coincida con `[itemprop="description"]`, `#p_ofertas` o `.box_detail`. El primero busca un atributo, el segundo un identificador HTML y el tercero una clase CSS. Un elemento como `<div id="p_ofertas">Turno mañana</div>` da `"Turno mañana"`. Si tampoco encuentra un elemento compatible, devuelve `""`.

`json.loads()` solo interpreta los datos incluidos en esas etiquetas. El ejemplo de `buscar_descripcion_jsonld()` muestra qué recibe esa función después de la conversión.

## `extraer_oferta(box, pagina_url)`

Convierte una tarjeta del listado en un diccionario con `puesto`, `empresa`, `ubicacion`, `modalidad` y `url`. `titulo` guarda el elemento HTML del enlace al puesto. `empresa_box` es el bloque donde busca la empresa y `empresa_link` es el enlace de empresa dentro del bloque, si aparece. `ubicacion_tag` guarda el elemento HTML de la ubicación. Si falta la empresa o la ubicación, su valor es `""`.

`href` es el atributo del enlace que indica su destino. Si falta el elemento del título o su `href`, la función devuelve `None` y el recorrido descarta esa tarjeta. `urljoin(pagina_url, href)` usa la dirección de la página como base para resolver los enlaces relativos. `extraer_modalidad()` completa la modalidad y `scrapear_ofertas()` agrega después la descripción.

```python
from bs4 import BeautifulSoup
from computrabajo import extraer_oferta

html = '<article><h2><a href="/ofertas/123">Analista de datos</a></h2></article>'
tarjeta = BeautifulSoup(html, "html.parser").select_one("article")
oferta = extraer_oferta(tarjeta, "https://pe.computrabajo.com/trabajo-de-software")

print(oferta["puesto"])  # Analista de datos
print(oferta["url"])     # https://pe.computrabajo.com/ofertas/123
print(oferta["modalidad"])  # Presencial
```

## `siguiente_pagina(soup, pagina_url)`

Busca el enlace que lleva a la próxima página de resultados. Recorre los enlaces con `href` y lee dos datos de cada uno.

- `rel` indica una relación con la página actual. El código busca `next` en ese atributo.
- `etiqueta` reúne el texto visible, el nombre accesible (`aria-label`), el título (`title`) y las clases CSS del enlace. Tras normalizar ese texto, busca `siguiente` o comprueba si el resultado completo es `›` o `»`.

Devuelve la URL completa de la primera coincidencia mediante `urljoin()`. Si termina el recorrido sin encontrarla, devuelve `None`. Ese valor permite que `scrapear_ofertas()` termine la paginación.

```python
from bs4 import BeautifulSoup
from computrabajo import siguiente_pagina

soup = BeautifulSoup('<a href="?p=2" rel="next">2</a>', "html.parser")
pagina = "https://pe.computrabajo.com/trabajo-de-software"
print(siguiente_pagina(soup, pagina))
# https://pe.computrabajo.com/trabajo-de-software?p=2
```

## `clave_oferta(url)`

Devuelve la parte de la URL que aparece antes del primer `#`. Lo que sigue al `#` se llama **fragmento** y puede indicar una sección dentro de una misma publicación. La función permite reconocer como repetidas las ofertas cuyos enlaces varían solo en el fragmento.

En `url.split("#", 1)[0]`, el `1` limita la división al primer `#`. `[0]` toma el primer elemento de la lista resultante. Si la URL carece de `#`, ese primer elemento es la URL completa, incluidos los parámetros que siguen a `?`, si aparecen.

```python
from computrabajo import clave_oferta

print(clave_oferta("https://empleos.example/oferta/123#requisitos"))
# https://empleos.example/oferta/123
print(clave_oferta("https://empleos.example/oferta/123#beneficios"))
# https://empleos.example/oferta/123
```

## `scrapear_ofertas(puesto, ubicacion, modalidad, nivel_ingles="", nivel_experiencia="")`

Coordina la extracción. Recibe el puesto, la ubicación, la modalidad y, opcionalmente, los niveles de inglés y experiencia. Devuelve una lista de diccionarios. Cada diccionario representa una oferta que pasó los filtros.

| Variable | Papel durante el recorrido |
| --- | --- |
| `url_actual` | Dirección de la página del listado que toca descargar. Empieza con `construir_url()` y se actualiza con `siguiente_pagina()`. |
| `urls_visitadas` | Conjunto de páginas del listado ya recorridas. Si la paginación vuelve a una de ellas, el `while` termina. |
| `urls_procesadas` | Conjunto de claves de ofertas ya vistas. Permite saltar tarjetas repetidas antes de volver a descargar su descripción. |
| `clave` | Dirección de una oferta sin fragmento, calculada con `clave_oferta()`. |
| `ofertas` | Lista donde se añaden las ofertas que coinciden con los filtros. Empieza vacía. |

Un **conjunto** (`set`) guarda valores únicos y permite preguntar con `in` si un elemento ya está registrado. Aquí se usan dos conjuntos porque una página del listado puede contener muchas ofertas y una misma oferta puede aparecer en varias páginas.

1. Abre una sesión con `with requests.Session() as session`. `with` hace que la sesión se cierre al salir del bloque.
2. Mientras haya una `url_actual` pendiente, la registra, descarga la página y convierte el HTML en `soup`.
3. Recorre las tarjetas, llama a `extraer_oferta()` y pasa a la siguiente tarjeta si el resultado es `None` o si su clave ya está en `urls_procesadas`.
4. Registra la clave, añade `descripcion` al diccionario y llama a `coincide_filtros()` de `filters.py`. Ese módulo compara el puesto con el título y la descripción, y aplica los demás filtros. Si el resultado es `True`, `ofertas.append(oferta)` agrega el diccionario.
5. Busca la siguiente página y repite. Cuando el `while` termina, devuelve `ofertas`. Si ninguna oferta pasó los filtros, devuelve `[]`. Un error de solicitud se propaga a quien llamó a la función.

Si la primera página incluye `/ofertas/123#requisitos` y la segunda incluye `/ofertas/123#beneficios`, ambas producen la misma `clave`. La segunda tarjeta se salta y la descripción se descarga una sola vez. Una llamada como `scrapear_ofertas("software", "Lima", "remoto")` hace solicitudes reales a Computrabajo. El módulo [scraper.py](scraper.md) usa la lista que devuelve para guardar la última búsqueda.
