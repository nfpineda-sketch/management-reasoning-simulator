"""La cadena de sucesión del registro del Management Trace, recorrida como cadena.

Arnés de **sólo lectura**. No genera ningún registro, no reescribe ninguno, no toca `clinical_core/`, el lector, los
baselines ni el índice histórico, y no amplía ninguna autoridad.

QUÉ HUECO CIERRA. `test_phase3_historical_record_versioning.py` ya comprueba mucho de cada registro **por separado**:
que su bloque de procedencia está completo (`v2`), que cada defecto se rechaza por su nombre (`v3`), que el sello es el
digesto de su contenido (`v5`), que nunca se sobrescribe con otro contenido (`v7`), que **todos** están indexados y son
byte por byte lo que el índice fija (`v8`), y que un sucesor deja donde estaba al registro que sucede (`v10`). Lo que
**ningún** arnés recorría es la cadena **entre** ellos: que el sucesor 7 nombra al 6, el 6 al 5, y así hasta una sola
raíz, sin ciclos y sin huérfanos. `v8` fija cada archivo; nadie seguía los enlaces.

QUÉ MIDE
  §1  los once registros publicados del ejemplo, y que ninguno es byte por byte otro;
  §2  la cadena: una sola raíz (`supersedes` vacío), cada eslabón nombra un archivo que existe, sin ciclos;
  §3  la evidencia: los once comparten el **mismo** `source_data_digest`, porque lo que cambia es el código que lee
      los eventos, no los eventos --que es justo lo que el contrato de versionado dice;
  §4  la **única** colisión de identidad del árbol, y que es el par en paralelo que se ordenó conservar íntegro.

LO QUE NO TOCA. El par en conflicto se conserva: las dos representaciones y su procedencia quedan donde están, y este
arnés **comprueba** que siguen las dos, en vez de elegir una.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

RUTA = pathlib.Path("docs/revision")
PATRON = "CLINICAL_MANAGEMENT_TRACE_EXAMPLE*.json"

#: Cuántos registros del ejemplo hay publicados. 2026-12-29 (`FD-GREEN-20`), conteo actualizado: 9 -> **11**, y la
#: cifra llevaba **uno sin mover**. Los dos que entraron desde que se escribió este arnés (`0ec126fd`) son sucesores
#: que el contrato de versionado obliga a sellar cuando cambia el código que lee los eventos, y de los dos **sólo uno
#: es de este cambio**:
#:   · `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_8.json` -- `9147db22`, la versión `CT-4` del lector, que pasó sin
#:     tocar este arnés y lo dejó en rojo;
#:   · `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_9.json` -- **este** cambio, el sucesor que obliga a sellar la
#:     reparación del `NameError` de `STATED` en `clinical_trace._framing_use`.
#: La cifra se deja explícita, y no derivada del propio glob, justamente para que crecer siga costando esta línea: un
#: conteo que se calculara solo dejaría de delatar un sello que nadie declaró. Lo que el arnés protege --una sola
#: raíz, cada eslabón con su archivo, sin ciclos, la misma evidencia debajo y la única colisión conservada-- se exige
#: igual más abajo y no depende de este número.
#: 2026-12-30 (`TD-837`), conteo actualizado: 11 -> **12**. El que entra es
#:   · `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_10.json` -- la versión `CT-5` del lector, que lleva al
#:     registro las tres capturas del encuentro. El ejemplo publicado **no gana ninguna palabra de un
#:     residente** --su encuentro no ofreció ninguna de las tres casillas--, y el sucesor se sella igual,
#:     porque el contrato liga una representación a SU código y no a si el resultado cambió.
#: Y **13** el mismo día: `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_11.json`, que no lo trae un lector nuevo
#: --la versión sigue en `CT-5`-- sino que `curricular_view.py` dejó fuera cuatro rutas de las capturas que no
#: son evidencia de nadie, y su digesto es parte de lo que el registro dice de sí mismo.
PUBLICADOS = 13

#: El par cuya identidad colisiona a propósito: dos representaciones de la misma sucesión, conservadas íntegras.
PAR_EN_PARALELO = ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3.json",
                   "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL.json")


def _registros() -> dict:
    """Cada registro publicado del ejemplo, por nombre de archivo, con su procedencia y su huella."""
    salida = {}
    for ruta in sorted(RUTA.glob(PATRON)):
        crudo = ruta.read_bytes()
        salida[ruta.name] = {"provenance": json.loads(crudo.decode("utf-8"))["provenance"],
                             "sha256": hashlib.sha256(crudo).hexdigest(),
                             "bytes": len(crudo)}
    return salida


def _antecesor(provenance: dict) -> str | None:
    """El archivo que un registro dice suceder, o `None` si es la raíz."""
    dicho = provenance.get("supersedes")
    if not dicho:
        return None
    if isinstance(dicho, dict):
        for valor in dicho.values():
            texto = str(valor)
            if texto.endswith(".json"):
                return pathlib.Path(texto).name
        return None
    return pathlib.Path(str(dicho)).name


# == 1 · los registros publicados ==================================================================================
def test_a1_hay_once_registros_publicados_del_ejemplo():
    assert len(_registros()) == PUBLICADOS, sorted(_registros())


def test_a2_ninguno_es_byte_por_byte_otro():
    """Dos tienen el mismo largo y distinto contenido: el largo no basta, la huella sí."""
    registros = _registros()
    huellas = [datos["sha256"] for datos in registros.values()]
    assert len(set(huellas)) == PUBLICADOS, "hay dos registros idénticos"
    # y que el largo por sí solo no distinguía: al menos dos lo comparten
    largos = [datos["bytes"] for datos in registros.values()]
    assert len(set(largos)) < PUBLICADOS, largos


# == 2 · la cadena, recorrida =======================================================================================
def test_b1_hay_una_sola_raiz_y_es_el_primer_registro():
    raices = [nombre for nombre, datos in _registros().items() if _antecesor(datos["provenance"]) is None]
    assert raices == ["CLINICAL_MANAGEMENT_TRACE_EXAMPLE.json"], raices


def test_b2_cada_eslabon_nombra_un_archivo_que_existe():
    registros = _registros()
    for nombre, datos in registros.items():
        antecesor = _antecesor(datos["provenance"])
        if antecesor is None:
            continue
        assert antecesor in registros, (nombre, antecesor)


def test_b3_desde_cualquier_registro_se_llega_a_la_raiz_sin_ciclos():
    registros = _registros()
    for nombre in registros:
        visto, actual = [], nombre
        while actual is not None:
            assert actual not in visto, f"ciclo en la cadena: {visto + [actual]}"
            visto.append(actual)
            actual = _antecesor(registros[actual]["provenance"])
        assert visto[-1] == "CLINICAL_MANAGEMENT_TRACE_EXAMPLE.json", visto


def test_b4_la_cadena_principal_tiene_ocho_eslabones_desde_el_septimo_sucesor():
    registros = _registros()
    largo, actual = 0, "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_7.json"
    while actual is not None:
        largo += 1
        actual = _antecesor(registros[actual]["provenance"])
    assert largo == 8, largo


# == 3 · la evidencia es la misma, y eso es lo que el contrato dice ================================================
def test_c1_los_once_comparten_el_mismo_digesto_de_su_evidencia():
    """Lo que cambia entre un registro y su sucesor es el CÓDIGO que lee los eventos, no los eventos."""
    digestos = {datos["provenance"]["source_data_digest"] for datos in _registros().values()}
    assert len(digestos) == 1, sorted(digestos)


def test_c2_y_sin_embargo_cada_uno_declara_su_propio_codigo_generador():
    huellas = {datos["provenance"]["generating_code_fingerprint"] for datos in _registros().values()}
    assert len(huellas) > 1, "si el código no cambió, no había por qué suceder"


# == 4 · la única colisión de identidad, conservada a propósito ====================================================
def test_d1_hay_exactamente_una_colision_de_identidad_en_todo_el_conjunto():
    identidades = {}
    for nombre, datos in _registros().items():
        identidades.setdefault(datos["provenance"]["record_id"], []).append(nombre)
    colisiones = {clave: sorted(valor) for clave, valor in identidades.items() if len(valor) > 1}
    assert len(colisiones) == 1, colisiones
    assert list(colisiones.values())[0] == sorted(PAR_EN_PARALELO), colisiones


def test_d2_las_dos_representaciones_en_conflicto_siguen_las_dos_y_con_su_procedencia():
    registros = _registros()
    for nombre in PAR_EN_PARALELO:
        assert nombre in registros, nombre
        assert registros[nombre]["provenance"]["generating_code_fingerprint"]
        assert registros[nombre]["provenance"]["generated_on"]
    # y difieren de verdad: distinto contenido bajo la misma identidad
    primera, segunda = (registros[nombre]["sha256"] for nombre in PAR_EN_PARALELO)
    assert primera != segunda


def test_d3_las_dos_dicen_suceder_al_mismo_antecesor():
    registros = _registros()
    antecesores = {_antecesor(registros[nombre]["provenance"]) for nombre in PAR_EN_PARALELO}
    assert antecesores == {"CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_2.json"}, antecesores


def test_d4_el_par_esta_declarado_y_no_es_un_hallazgo_nuevo():
    """Seis sitios del árbol lo nombran, el registro de deuda y el índice histórico entre ellos."""
    import subprocess
    salida = subprocess.run(["grep", "-rl", "SUCCESSOR_3_PHASE5_PARALLEL", "--include=*.py", "--include=*.md",
                             "--include=*.json", "."], capture_output=True, text=True)
    nombrado = [linea for linea in salida.stdout.splitlines() if linea.strip()]
    assert len(nombrado) >= 4, nombrado
    assert any("REGISTRO_DEUDA_TECNICA" in linea for linea in nombrado), nombrado
    assert any("HISTORICAL_RECORD_INDEX" in linea for linea in nombrado), nombrado


# == 5 · este arnés no escribe nada ================================================================================
def test_e1_no_genera_ni_reescribe_ningun_registro():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "docs/revision/"], capture_output=True, text=True)
    assert salida.stdout.strip() == "", salida.stdout
