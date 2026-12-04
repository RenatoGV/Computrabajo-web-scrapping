# `exportar.py`

Este módulo convierte una lista de ofertas en texto con formato CSV, que se puede abrir con una hoja de cálculo. La primera línea contiene los nombres de las columnas y cada línea siguiente representa una oferta. La [interfaz web](frontend.md) usa ese texto para descargar `ofertas.csv`.

## `CAMPOS_CSV`

Es la lista que fija el orden de las columnas. Cada nombre corresponde a una clave en los diccionarios de ofertas.

| Columna | Contenido |
| --- | --- |
| `puesto` | Título de la oferta de trabajo. |
| `empresa` | Nombre de la empresa. |
| `ubicacion` | Lugar que figura en la oferta. |
| `modalidad` | Tipo de trabajo, por ejemplo `Remoto`. |
| `url` | Enlace a la publicación. |

La descripción se usa al mostrar los detalles en la interfaz. El CSV contiene las cinco columnas de `CAMPOS_CSV`.

## `generar_csv(ofertas)`

Recibe una lista de diccionarios (`list[dict]`) y devuelve una cadena de texto (`str`). La cadena se prepara en memoria y el navegador la descarga cuando el usuario pulsa **Exportar CSV**.

1. `salida = StringIO(newline="")` crea un objeto que recibe texto como si fuera un archivo. Los datos quedan en memoria. `newline=""` delega el manejo de los saltos de línea al escritor CSV.
2. `escritor` es un objeto `csv.DictWriter`. Coloca cada valor en la columna que corresponde a su clave, siguiendo el orden de `CAMPOS_CSV`. `delimiter=";"` separa las columnas con punto y coma. `extrasaction="ignore"` ignora claves adicionales como `descripcion`. Si falta una clave de `CAMPOS_CSV`, su celda queda vacía.
3. `writeheader()` escribe los nombres de las columnas. `writerows(ofertas)` agrega una fila por diccionario. Si un valor contiene el separador o un salto de línea, el escritor lo pone entre comillas para mantenerlo dentro de una celda.
4. `salida.getvalue()` obtiene todo el texto escrito. La función le antepone `"\ufeff"`, un carácter invisible conocido como **BOM**. Al guardar el texto como UTF-8, esa marca ayuda a que programas como Excel reconozcan la codificación y lean tildes y eñes correctamente.

```python
from exportar import generar_csv

ofertas = [
    {
        "puesto": "Analista de datos",
        "empresa": "Datos; Perú",
        "ubicacion": "Áncash",
        "modalidad": "Remoto",
        "url": "https://empleos.example/oferta/123",
        "descripcion": "Se requiere Python.",
    }
]

texto_csv = generar_csv(ofertas)
print(texto_csv.lstrip("\ufeff"), end="")
```

En el ejemplo, `lstrip("\ufeff")` quita la marca al imprimir para mostrar el contenido visible. La cadena original `texto_csv` conserva la marca.

```csv
puesto;empresa;ubicacion;modalidad;url
Analista de datos;"Datos; Perú";Áncash;Remoto;https://empleos.example/oferta/123
```

Si se llama a `generar_csv([])`, el resultado contiene la marca y la fila de encabezados. Así, una búsqueda sin coincidencias todavía tiene una estructura de columnas al descargar el CSV.
