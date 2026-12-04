import re
import unicodedata

def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto).strip().lower()

NIVEL_INGLES = {
    "basico": ["basico", "basic", "elementary", "principiante", "beginner", "a1", "a2"],
    "medio": ["medio", "intermedio", "intermediate", "b1", "b2"],
    "alto": ["alto", "avanzado", "advanced", "fluido", "fluent", "bilingue", "bilingual", "c1", "c2"]
}

EXPERIENCIA = {
    "6 meses": [
        r"\b(?:6|seis)\s+meses?\b",
        r"\b(?:6|six)[- ]months?\b",
        r"\bmedio ano\b",
        r"\b0[,.]5\s+anos?\b",
        r"\bhalf[- ](?:a[- ]?)?year\b",
    ],
    "1 ano": [
        r"\b(?:1|un|uno|one)\s*\+?\s*(?:ano|anos|year|years)\b",
        r"\b12\s+meses?\b",
        r"\b1\s*(?:a|al|-|to)\s*2\s+(?:anos?|years?)\b",
        r"\b1\s*(?:a|al|-|to)\s*3\s+(?:anos?|years?)\b",
    ],
    "2 anos": [
        r"\b(?:2|dos|two)\s*\+?\s*(?:anos?|years?)\b",
        r"\b24\s+meses?\b",
        r"\b1\s*(?:a|al|-|to)\s*2\s+(?:anos?|years?)\b",
        r"\b1\s*(?:a|al|-|to)\s*3\s+(?:anos?|years?)\b",
        r"\b2\s*(?:a|al|-|to)\s*3\s+(?:anos?|years?)\b",
    ],
    "3 anos o mas": [
        r"\b(?:[3-9]|\d{2,}|tres|cuatro|cinco|seis|siete|ocho|nueve|ten|eleven|twelve)\s*\+?\s*"
        r"(?:anos?|years?)\b",
        r"\b(?:[3-9]|\d{2,}|tres|cuatro|cinco|seis|siete|ocho|nueve|ten|eleven|twelve)\s*"
        r"(?:a|al|-|to)\s*(?:[3-9]|\d{2,}|tres|cuatro|cinco|seis|siete|ocho|nueve|ten|eleven|twelve)\s+"
        r"(?:anos?|years?)\b",
        r"\b(?:36|48|60)\s+months?\b",
    ]
}

def coincide_nivel_ingles(descripcion: str, nivel: str) -> bool:
    nivel = normalizar(nivel)

    if not nivel or nivel == "sin especificar":
        return True

    texto = normalizar(descripcion)
    niveles_encontrados = set()

    # Compara el nivel en la misma oración que menciona inglés
    for oracion in re.split(r"[.!?;\n]+", texto):
        if "ingles" not in oracion and "english" not in oracion:
            continue

        for nivel_detectado, indicadores in NIVEL_INGLES.items():
            if any(
                re.search(rf"\b{re.escape(indicador)}\b", oracion)
                for indicador in indicadores
            ):
                niveles_encontrados.add(nivel_detectado)

    # Si se menciona inglés sin indicar el nivel, no se descarta la oferta
    return not niveles_encontrados or nivel in niveles_encontrados

def coincide_nivel_experiencia(descripcion: str, nivel: str) -> bool:
    nivel = normalizar(nivel)
    if not nivel or nivel == "sin especificar":
        return True

    texto = normalizar(descripcion)
    patrones = EXPERIENCIA.get(nivel, [])
    return any(re.search(patron, texto) for patron in patrones)


def coincide_filtros(
    oferta: dict,
    puesto: str,
    ubicacion: str,
    modalidad: str,
    nivel_ingles: str = "",
    nivel_experiencia: str = "",
) -> bool:
    puesto_normalizado = normalizar(puesto).split()

    descripcion = oferta.get("descripcion", "")
    texto_puesto = normalizar(oferta.get("puesto", "") + " " + descripcion)

    lugar = normalizar(oferta.get("ubicacion", ""))
    oferta_normalizado = normalizar(oferta.get("modalidad", ""))
    busqueda_normalizada = normalizar(modalidad)

    if not all(palabra in texto_puesto for palabra in puesto_normalizado):
        return False

    if ubicacion and normalizar(ubicacion) not in lugar:
        return False

    if not coincide_nivel_ingles(descripcion, nivel_ingles):
        return False

    if not coincide_nivel_experiencia(descripcion, nivel_experiencia):
        return False

    if busqueda_normalizada == "hibrido":
        busqueda_normalizada = "presencial y remoto"
    elif busqueda_normalizada == "teletrabajo":
        busqueda_normalizada = "remoto"

    return not busqueda_normalizada or oferta_normalizado == busqueda_normalizada