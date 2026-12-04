# `frontend/app.py`

Este archivo crea la interfaz web con Streamlit. Desde ella se puede buscar empleo, revisar los detalles de las ofertas y descargar los resultados en CSV. El archivo organiza la pantalla con instrucciones que se ejecutan de arriba hacia abajo y llamadas a Streamlit, como `st.selectbox()` para mostrar un menú de opciones.

Desde la raíz del proyecto, con las dependencias instaladas, se abre la interfaz con este comando.

```cmd
streamlit run frontend/app.py
```

## Cómo recorre la aplicación una búsqueda

1. **Prepara la pantalla.** `st.set_page_config()` establece el título de la pestaña y la distribución de la página. El HTML organiza partes del contenido y el CSS define detalles visuales como colores, tamaños y bordes.
2. **Recibe los filtros.** El formulario en la barra lateral recoge el puesto o las palabras clave, el departamento, la modalidad, el nivel de inglés y la experiencia. **Buscar ofertas** envía esos valores juntos. Si el puesto está vacío, se usa `software`. Las opciones **Todos** y **Todas** se traducen en cadenas vacías para omitir el filtro correspondiente.
3. **Llama al buscador.** `buscar_ofertas()` de [scraper.py](scraper.md) devuelve una lista de ofertas. La pantalla muestra un indicador de carga durante la consulta y un mensaje si ocurre un error. Si la búsqueda termina sin coincidencias, la interfaz muestra un aviso.
4. **Muestra los resultados.** Los contadores indican cuántas ofertas, empresas y modalidades hay. Para empresas y modalidades se cuentan los valores distintos que contienen texto. Cada tarjeta muestra el puesto, la empresa y la ubicación. **Ver detalles** despliega la modalidad y la descripción si está disponible. Cuando existe un enlace, se puede abrir la publicación original.
5. **Prepara la descarga.** `generar_csv()` de [exportar.py](exportar.md) convierte la lista en el contenido de `ofertas.csv`. El botón **Exportar CSV** se habilita después de enviar la primera búsqueda. Si la lista está vacía, el CSV contiene los encabezados.

## Nombres que ayudan a seguir el código

| Nombre | Qué representa |
| --- | --- |
| `st` | Alias de `streamlit`. Permite escribir, por ejemplo, `st.write()` para mostrar texto. |
| `ROOT_DIR` | Ruta de la carpeta principal del proyecto. Se añade a `sys.path`, la lista de lugares donde Python busca módulos, para poder importar `scraper` y `exportar` desde `frontend/`. |
| `DEPARTAMENTOS_PERU` | Lista de opciones que se usa para crear el selector de departamento. |
| `buscar` | Valor que devuelve el botón del formulario. Es `True` durante la ejecución que procesa el envío. |
| `st.session_state` | Espacio donde Streamlit conserva valores de la sesión cuando vuelve a ejecutar el archivo. |
| `filtros_aplicados` | Diccionario con las opciones enviadas en la búsqueda. |
| `ofertas` y `resultados` | `ofertas` viene del estado de la sesión. `resultados` es una copia de la lista que se usa para el listado y la descarga. |
| `busqueda_realizada` y `error_busqueda` | Indican si se envió una búsqueda y guardan el mensaje de error si falló. |
| `i` y `oferta_seleccionada` | `i` es la posición de la oferta en el listado, empezando en `0`. `oferta_seleccionada` guarda la posición cuyos detalles están abiertos, o `None` cuando todos están cerrados. |

Streamlit vuelve a ejecutar el archivo al interactuar con varios controles. El estado de la sesión deja que la lista siga visible, por ejemplo al pulsar **Ver detalles**. En ese caso cambia la oferta seleccionada y `st.rerun()` actualiza la pantalla con el detalle desplegado.

Si una persona escribe `python`, elige `Lima` y selecciona `Remoto`, el frontend recoge esos valores y se los pasa al buscador. Si recibe dos ofertas de la misma empresa y ambas son remotas, muestra dos ofertas, una empresa y una modalidad. Las tarjetas y el CSV se generan a partir de la lista devuelta en esa búsqueda.
