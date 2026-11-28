import csv
from io import StringIO

CAMPOS_CSV = [
    "puesto",
    "empresa",
    "ubicacion",
    "modalidad",
    "url",
]

def generar_csv(ofertas: list[dict]) -> str:
    salida = StringIO(newline="")
    escritor = csv.DictWriter(
        salida,
        fieldnames=CAMPOS_CSV,
        delimiter=";",
        extrasaction="ignore",
    )
    escritor.writeheader()
    escritor.writerows(ofertas)
    return "\ufeff" + salida.getvalue()
