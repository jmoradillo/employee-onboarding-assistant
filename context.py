"""Carga y selección de contexto (dueño: A).

Elige los docs y FAQ más relevantes para cada consulta según keywords,
departamento, perfil y día de onboarding. Ver «Estrategia de contexto» en el README.
"""

import json

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")

def normalizar(texto: str) -> str:
    """Normaliza el texto para la búsqueda de keywords.
    """
    texto = texto.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    texto = texto.replace("ü", "u").replace("ñ", "n")
    for signo in [".", ",", ";", ":", "¡", "!", "¿", "?", "(", ")", "[", "]", "{", "}", "\"", "'"]:
        texto = texto.replace(signo, " ")
    texto = " ".join(texto.split())
    return texto

STOPWORDS = {
    # Preposiciones y conjunciones
    "para", "desde", "hasta", "hacia", "entre", "sobre",
    "pero", "aunque", "como", "cuando", "porque",

    # Pronombres y determinantes
    "ellos", "ellas", "unos", "unas",
    "esto", "esta", "este", "estos", "estas",
    "esos", "esas", "aquello", "aquel", "aquella",
    "nosotros", "vosotros",

    # Interrogativos
    "donde", "cual", "cuales", "quien", "quienes",
    "cuanto", "cuantos", "cuanta", "cuantas",

    # Verbos genericos
    "hacer", "hago", "hace", "estar", "estoy",
    "esta", "estan", "haber", "habia",
    "tengo", "tener", "tiene", "teneis", "tienen",
    "puedo", "puede", "podria", "poder",
    "debo", "debe", "deberia", "deber",
    "quiero", "queria", "quisiera",
    "necesito", "gustaria", "saber",
    "somos", "siendo", "sido",

    # Expresiones genericas
    "tambien", "ademas", "algo", "algun",
    "alguna", "algunos", "algunas", "otro", "otra",
    "otros", "otras", "todo", "toda", "todos", "todas",
    "favor", "hola", "buenas", "gracias",
    "mucho", "mucha", "muchos", "muchas",
    "podrias", "puedes", "podemos", "decirme",
    "explicarme", "ayudarme", "indicarme"
}

KEEPWORDS = {"crm", "2fa", "git"}

def extraer_keywords(consulta: str) -> list[str]:
    """Extrae keywords de la consulta para la búsqueda de contexto.
    """
    consulta = normalizar(consulta)
    return [palabra for palabra in consulta.split() if len(palabra) > 3 and palabra not in STOPWORDS or palabra in KEEPWORDS]

def puntuar(texto: str, keywords: list[str]) -> int:
    """CUenta cuantas keywords aparecen en el texto."""
    texto = normalizar(texto)
    puntos = 0
    for keyword in keywords:
        if keyword in texto:
            puntos += 1
    return puntos

def texto_doc(doc) -> str:
    """Devuelve el texto de un doc para la búsqueda de keywords."""
    return doc["titulo"] + " " + doc["cuerpo"] + " " + " ".join(doc["tags"])

def texto_faq(faq: dict) -> str:
    """Devuelve el texto de un faq para la búsqueda de keywords."""
    return faq["pregunta"] + " " + faq["respuesta_corta"] + " " + " ".join(faq["tags"])


DEPARTAMENTOS_COMUNES = {"people", "it"}

def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día."""
    keywords = extraer_keywords(consulta)

    candidatos = []
    for doc in cargar_docs():
        if doc.get("departamento") in DEPARTAMENTOS_COMUNES or doc.get("departamento") == empleado.get("departamento"):                  # 1. el doc es común O es del departamento del empleado
            nota = nota_doc(doc, keywords, empleado)           # 2. la nota de este doc
            if "primer_dia" in doc.get("tags", []):
                if dia == 1:
                    nota += BONUS
                else:
                    nota -= BONUS   # 3. si es el primer día, solo se muestran docs marcados como primer_dia
            if nota > 0:
                candidatos.append((nota, doc))

    candidatos.sort(key=lambda par: par[0], reverse=True)
    docs = [doc for nota, doc in candidatos[:MAX_DOCS]]

    candidatas = []
    for faq in cargar_faq():
        nota = puntuar(texto_faq(faq), keywords)            # keywords de la consulta que hay en el texto de esta FAQ
        if nota > 0:
            candidatas.append((nota, faq))

    candidatas.sort(key=lambda par: par[0], reverse=True)
    faqs = [faq for nota, faq in candidatas[:MAX_FAQ]]

    return docs, faqs

INTERESES_PERFIL = {
    "dev_junior": {
        "github", "repositorio", "hardware", "buddy", "checklist"
    },
    "comercial": {
        "clientes", "confidencial", "datos", "hibrido", "presencia"
    },
    "remoto_eu": {
        "convenio", "local", 
    }
}

BONUS = 0.25
def nota_doc(doc:dict, keywords: list[str], empleado: dict) -> float:
    """Devuelve una nota de relevancia para un doc dado los keywords y el empleado."""
    texto = texto_doc(doc)
    nota = puntuar(texto, keywords)
    if doc.get("departamento") == empleado.get("departamento"):
        nota += BONUS
    intereses = INTERESES_PERFIL.get(empleado.get("perfil"), set())
    if puntuar(texto, intereses) > 0:
        nota += BONUS
    return nota