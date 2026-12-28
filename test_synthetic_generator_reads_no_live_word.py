"""`TD-512`: el generador de casos sinteticos no lee la consciencia de ningun encuentro vivo.

Cuando `synthetic_case_generator.py` paso a ser un modulo de produccion (`TD-505`, `TD-509`), el escaneo de lectores
de `mental_status` --el que sostiene el veredicto `CONSCIOUSNESS_AUTHORITY_ISOLATED`-- empezo a abrirlo y encontro
tres sitios sin clasificar. Clasificarlos es una lectura del codigo a mano, que es lo que el contrato de esa tabla
pide; esta prueba **mide** lo que esa lectura afirma, para que la clasificacion no sea una declaracion.

Lo que se mide, por AST y corriendo el generador, es que **de donde** sale cada valor de la consciencia es una
llegada AUTORIZADA --la de la configuracion del candidato, o la del caso ancla del banco-- y nunca el estado de un
encuentro. No afloja ninguna garantia: si manana un sitio del generador leyera el observable vivo, esta prueba
falla, y el recuento de lectores vivos de `test_phase3_dormant_guards.py` tambien.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KEY = "mental_status"
#: De donde puede salir un valor de la consciencia en este modulo: la configuracion del candidato, su llegada, y un
#: caso del banco leido por su identificador. Cualquier otro origen es un lector del observable vivo.
#: `observable` NO esta en la lista, y el control positivo es lo que lo demostro: un estado vivo tambien tiene un
#: `observable`, asi que aceptar esa palabra habria dejado pasar `state["observable"]["mental_status"]`. Lo que
#: distingue a una llegada autorizada no es que se llame observable: es de donde viene.
AUTHORED_SOURCES = ("configuration", "arrival", "variants")


def _sites():
    """Cada expresion del modulo que nombra la clave, con la funcion donde vive y su codigo fuente."""
    source = (ROOT / "synthetic_case_generator.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    lines = source.splitlines()
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for sub in ast.walk(node):
            literal = isinstance(sub, ast.Constant) and sub.value == KEY
            attribute = isinstance(sub, ast.Attribute) and sub.attr == KEY
            if literal or attribute:
                found.append({"function": node.name, "line": sub.lineno,
                              "text": lines[sub.lineno - 1].strip()})
    return found


def test_cada_lectura_de_la_consciencia_sale_de_una_llegada_autorizada():
    """Ningun sitio del generador toma la consciencia de otra cosa que una llegada autorizada."""
    ajenos = [site for site in _sites()
              if not any(word in site["text"] for word in AUTHORED_SOURCES)]
    assert not ajenos, ("el generador lee la consciencia de un origen que no es una llegada autorizada: "
                        f"{ajenos}")


def test_el_generador_no_nombra_el_estado_de_un_encuentro_donde_lee_la_consciencia():
    """La prueba de arriba acepta un nombre autorizado; esta rechaza los nombres del estado vivo en la misma linea."""
    vivos = ("state", "observable_view", "encounter.state", "st.session_state", "events")
    culpables = [site for site in _sites()
                 if any(f"{word}[" in site["text"] or f"{word}." in site["text"] for word in vivos)]
    assert not culpables, f"el generador lee la consciencia del estado de un encuentro: {culpables}"


def test_las_trayectorias_no_miran_la_consciencia_en_absoluto():
    """`COURSE_FIELDS` es lo que el curso de un manejo muestra; la consciencia no esta ahi, y eso es medido."""
    import synthetic_case_generator as generator
    assert KEY not in generator.COURSE_FIELDS, generator.COURSE_FIELDS


def test_control_positivo_un_sitio_que_leyera_el_estado_vivo_seria_rechazado():
    """Sin esto, las dos pruebas de arriba podrian pasar porque no miran nada."""
    import test_synthetic_generator_reads_no_live_word as self_module
    real = self_module._sites
    inventado = [{"function": "inventada", "line": 0, "text": 'mental = state["observable"]["mental_status"]'}]
    try:
        self_module._sites = lambda: real() + inventado
        for prueba in (test_cada_lectura_de_la_consciencia_sale_de_una_llegada_autorizada,
                       test_el_generador_no_nombra_el_estado_de_un_encuentro_donde_lee_la_consciencia):
            try:
                prueba()
            except AssertionError:
                continue
            raise AssertionError(f"{prueba.__name__} no rechaza un sitio que lee el estado vivo")
    finally:
        self_module._sites = real


def test_la_clasificacion_de_la_tabla_coincide_con_lo_medido():
    """Los tres sitios que la tabla clasifica son los tres que el escaneo encuentra, ni uno mas."""
    import test_gi_preauthority_review as review
    scan = review.scan_readers(str(ROOT))
    medidos = set(scan["sites"].get("synthetic_case_generator.py") or {})
    clasificados = set(review.READER_TABLE["synthetic_case_generator.py"])
    assert medidos == clasificados == {"<module>", "build_case", "coherence"}, (medidos, clasificados)
    for funcion in sorted(clasificados):
        fila = review.classify("synthetic_case_generator.py", funcion)
        assert fila["where"] not in review.LIVE, (funcion, fila)
