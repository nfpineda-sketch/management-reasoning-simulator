"""Every word a screen writes can be said in Spanish (faculty, 2026-09-26).

The same guard the documents have: the portals' own literals are collected
from their source, and each must be in the reviewed catalog. Editing an
English sentence breaks this until its Spanish is updated too.
"""
import ast
import re
from pathlib import Path

import pytest

import report_language

ROOT = Path(__file__).resolve().parent
SCREENS = ("resident_portal.py", "management_trace_portal.py", "faculty_portal.py", "rubric_portal.py",
           "progress_portal.py", "image_bank_portal.py", "account_portal.py", "curriculum_runtime.py",
           "faculty_cohort.py", "evidence_views.py", "portfolio.py", "resident_pages.py",
           "clinical_trace_view.py", "case_workshop_screen.py",
           # La décima etapa de la ruta de demostración docente: también es pantalla, así que también habla español.
           "demo_route_screen.py", "demo_route_feedback.py")


def screen_strings(name):
    tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
    docstrings = {ast.get_docstring(node, clean=False) for node in ast.walk(tree)
                  if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module))}
    raised = {inner.value for node in ast.walk(tree) if isinstance(node, ast.Raise)
              for inner in ast.walk(node) if isinstance(inner, ast.Constant) and isinstance(inner.value, str)}
    found = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
            continue
        # `\.\*` salió de esta lista el 2026-12-23: estaba para saltarse expresiones regulares y además eximía
        # cualquier frase que cerrara una negrita con punto (`...Generated.** The ...`), que es texto que una persona
        # lee. Medido antes de quitarlo: ninguna cadena de ninguna pantalla dependía de esa exención salvo las de
        # `case_workshop_screen.py`, así que el censo se vuelve más estricto y no se afloja nada (`TD-482`).
        if node.value in docstrings or node.value in raised or re.search(r"\\[sdwb]|\(\?:|%[YmdHM]", node.value):
            continue
        if re.search(r"\b(margin|display|font-size|width|color)\s*:", node.value):  # a stylesheet, no words
            continue
        words = re.sub(r"<[^>]*>?", "", node.value).strip(" *#")
        if any(words.startswith(name) for name in report_language.KEEP):
            continue
        if len(words) > 12 and " " in words and any(c.isalpha() for c in words):
            found.append(node.value)
    return list(dict.fromkeys(found))


@pytest.mark.parametrize("name", SCREENS)
def test_every_word_the_screen_writes_can_be_said_in_spanish(name):
    # A literal may be said whole, or without the bold or heading marks around it.
    absent = [text for text in screen_strings(name)
              if report_language.missing([text], "es") and report_language.missing([text.strip(" *#")], "es")]
    assert not absent, f"{len(absent)} string(s) in {name} have no Spanish:\n  " + "\n  ".join(map(repr, absent[:40]))


def test_english_is_returned_untouched():
    import screen_language
    assert screen_language.t("Your Management Trace") == "Your Management Trace"


@pytest.mark.parametrize("name", SCREENS)
def test_every_wrapped_phrase_is_in_the_catalog_as_written(name):
    """What a screen asks the catalog for is looked up exactly, so it must be there exactly, with its values."""
    tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
    asked = {node.args[0].value for node in ast.walk(tree)
             if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "_t"
             and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)}
    absent = report_language.missing(asked, "es")
    assert not absent, absent
    for text in asked - set(report_language.KEEP):
        assert sorted(re.findall(r"\{[^}]*\}", text)) == sorted(re.findall(r"\{[^}]*\}", report_language.ES[text])), text


# == `TD-507`: las palabras que una pantalla escribe pero esta guarda exime ========================================
# El censo de arriba sólo mira cadenas de **más de 12 caracteres y con un espacio**, para no exigirle español a los
# literales que no son texto: claves, identificadores, rutas. La exención es correcta y no se toca. Pero deja fuera
# una clase de texto que sí se lee: las palabras **de una sola palabra** que la barra imprime tal cual. La palabra del
# rol es el caso: `Resident` tenía su español desde siempre y `Faculty` y `Admin` no, así que en la MISMA barra una
# residente leía «Residente» y una docente leía «Faculty». No lo cazó ninguna prueba; lo vio una captura del portal.
#
# Lo que sigue cierra la clase, no el caso: los roles se leen de donde el sistema los declara --`account_store.ROLES`,
# el mismo conjunto que la restricción CHECK de la tabla-- y no de una lista escrita a mano aquí, de modo que un rol
# nuevo llega a esta prueba por sí solo.

def test_la_palabra_del_rol_se_dice_en_espanol_cualquiera_que_sea_el_rol():
    import account_store
    sin_espanol = [rol.capitalize() for rol in sorted(account_store.ROLES)
                   if report_language.missing([rol.capitalize()], "es")]
    assert not sin_espanol, (
        "la barra imprime la palabra del rol con `_t(role.capitalize())`, así que cada rol necesita su español; "
        f"sin él: {sin_espanol}")


def test_el_aviso_de_interpretacion_de_idioma_se_dice_en_espanol():
    """Lo escribe `app.py`, que no está en SCREENS porque no es una pantalla sino la aplicación entera.

    `app.py` tiene miles de literales y la mayoría no son texto de pantalla, así que meterlo en el censo de arriba
    pediría español para cosas que nadie lee. Esta prueba cubre lo que sí se lee y se sabe que se lee: las dos frases
    que la barra muestra a una cuenta docente. **Limitación declarada**: el resto de `app.py` no está censado, y un
    literal nuevo suyo que llegue a la pantalla no lo caza ninguna prueba.
    """
    avisos = ["Local language interpretation is active.", "AI language interpretation is active."]
    assert not report_language.missing(avisos, "es")
    fuente = (ROOT / "app.py").read_text(encoding="utf-8")
    for aviso in avisos:
        assert f'_record_words("{aviso}")' in fuente, f"{aviso!r} tiene que pasar por el traductor, no ir literal"
