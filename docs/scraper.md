# `scraper.py`

Este módulo recibe los filtros, llama a `computrabajo.py` para obtener las ofertas y guarda el resultado como JSON. La interfaz web usa su función `buscar_ofertas()`. Al ejecutar el archivo desde la consola, `main()` recoge los argumentos y llama a esa misma función.

Un **diccionario** guarda datos con nombres llamados claves. Por ejemplo, `{"puesto": "Analista Python"}` es un diccionario con la clave `puesto`. El proyecto representa una búsqueda como una lista de diccionarios, uno por oferta. **JSON** es un formato de texto que permite guardar esa lista en un archivo y leerla más adelante.

## `SALIDA`

Es la ruta del archivo `data/ofertas.json`. El nombre aparece en mayúsculas por la convención de Python para los valores que se usan como constantes. `Path` representa rutas de archivos y carpetas, y `__file__` indica la ruta de este módulo. `Path(__file__).resolve().parent` obtiene la carpeta donde está `scraper.py`. Los operadores `/` unen esa carpeta, `data` y `ofertas.json` para construir la ruta. Así, el archivo queda en el proyecto aunque la búsqueda se inicie desde otra carpeta.

## `guardar_ofertas(ofertas)`

Recibe la lista `ofertas` y escribe su contenido en `SALIDA`. La anotación `list[dict]` indica que se espera una lista de diccionarios. `-> None` indica que la función se llama para realizar la escritura y que, al terminar, devuelve `None`.

1. `SALIDA.parent` apunta a la carpeta `data`. `mkdir(parents=True, exist_ok=True)` crea las carpetas necesarias y permite que ya existan.
2. `SALIDA.open("w", encoding="utf-8")` abre el archivo para escribir. El modo `"w"` crea el archivo si falta y reemplaza su contenido si ya existe. Dentro del bloque `with`, `archivo` representa el archivo abierto. Python lo cierra al salir del bloque.
3. `json.dump()` convierte la lista a JSON y la escribe en el archivo. `ensure_ascii=False` conserva caracteres como `ñ` y `á` de forma legible. `indent=3` pone tres espacios de sangría por nivel.

Una llamada directa puede guardar una lista pequeña sin hacer una búsqueda. Al ejecutarla se reemplaza el contenido de `data/ofertas.json`.

```python
from scraper import guardar_ofertas

guardar_ofertas([{"puesto": "Analista Python", "ubicacion": "Áncash"}])
```

El archivo resultante contiene este JSON. Una búsqueda real incluye también los demás campos que extrae `computrabajo.py`.

```json
[
   {
      "puesto": "Analista Python",
      "ubicacion": "Áncash"
   }
]
```

## `buscar_ofertas(puesto="software", ubicacion="", modalidad="", nivel_ingles="", nivel_experiencia="")`

Recibe hasta cinco filtros y los pasa a `scrapear_ofertas()`, importada desde [computrabajo.py](computrabajo.md). Si se omite el puesto o se pasa una cadena vacía (`""`), usa `"software"`. Los demás parámetros se pueden dejar vacíos para omitir esos filtros.

| Parámetro | Qué indica | Ejemplo |
| --- | --- | --- |
| `puesto` | Puesto o palabras que se buscan en el título y la descripción. | `"python django"` |
| `ubicacion` | Texto que debe aparecer en la ubicación de la oferta. | `"Lima"` |
| `modalidad` | Modalidad de trabajo solicitada. | `"remoto"` |
| `nivel_ingles` | Nivel que se comprueba con el texto de la descripción. | `"Medio"` |
| `nivel_experiencia` | Duración que se busca en la descripción. | `"1 año"` |

La variable `ofertas` recibe el resultado de `scrapear_ofertas()`. Después `guardar_ofertas(ofertas)` escribe el JSON y `return ofertas` entrega la misma lista a quien llamó a la función. Una búsqueda que termina con cero coincidencias guarda `[]` y devuelve esa lista vacía.

```python
from scraper import buscar_ofertas

ofertas = buscar_ofertas(puesto="python", ubicacion="Lima", modalidad="remoto")
print(len(ofertas))  # Cantidad de coincidencias que devolvió la búsqueda
```

Este ejemplo consulta Computrabajo y guarda el resultado. Al nombrar los parámetros con `puesto=`, `ubicacion=` y `modalidad=`, se puede leer qué significa cada valor. La [interfaz web](frontend.md) llama a esta función y muestra la lista devuelta.

## `main()`

Es el punto de entrada para la consola. `parser` es el objeto de `argparse` que define los argumentos aceptados. Cada llamada a `add_argument()` registra una opción como `--puesto`. `args` es el objeto que devuelve `parser.parse_args()` con los valores que se escribieron en la consola. Por ejemplo, `args.ubicacion` guarda el valor enviado después de `--ubicacion`.

```cmd
python scraper.py --puesto "python" --ubicacion "Lima" --modalidad "remoto"
```

Con ese comando, `main()` llama a `buscar_ofertas("python", "Lima", "remoto")` y muestra en la terminal cuántas ofertas se guardaron y la ruta del JSON. `len(ofertas)` cuenta los elementos de la lista, y la `f` delante del texto de `print()` permite insertar el conteo y la ruta dentro del mensaje.

La consola acepta `--puesto`, `--ubicacion` y `--modalidad`. Si se proporciona la modalidad, `argparse` comprueba que pertenezca a las opciones permitidas por `choices` (`""`, `presencial`, `remoto` o `hibrido`). El nivel de inglés y el de experiencia se pueden pasar al llamar a `buscar_ofertas()` desde Python, como hace el frontend.

## `if __name__ == "__main__"`

Python asigna el valor `"__main__"` a `__name__` cuando se ejecuta directamente `python scraper.py`. En ese caso, la condición llama a `main()`. Si otro archivo hace `from scraper import buscar_ofertas`, el módulo se importa con el nombre `scraper` y las funciones quedan disponibles para llamarlas desde ese archivo.
