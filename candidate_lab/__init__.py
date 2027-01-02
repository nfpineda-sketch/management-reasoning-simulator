"""Punto 5 del mandato del 2026-12-29: el LABORATORIO DEL CANDIDATO, el modo docente y experimental en el que una
persona docente **juega** con encuentros sostenidos por los mecanismos candidatos del núcleo común.

QUÉ ES, EN UNA FRASE. La misma fisiología candidata, el mismo lector de órdenes y el mismo camino de órdenes del
encuentro real, corriendo en una página explícitamente experimental donde **lo que se muestra al lado del paciente
es el valor del núcleo común y lo dice**.

QUÉ **NO** ES. No es un segundo motor. Esta capa no integra, no deriva, no compone y no calcula ninguna cantidad
fisiológica: toda la fisiología sale de `clinical_core.integration.run`, invocada por la **única primitiva de
ejecución** del repositorio (`runtime_shadow_families.ShadowPhysiologyRunner.advance`), que esta capa alcanza a
través de `pilot_acceptance.Encounter`. Si se borra este paquete entero, no desaparece ni una ecuación.

CÓMO ALCANZA EL NÚCLEO, Y POR QUÉ ASÍ. **No importa `runtime_shadow` ni `runtime_authority`.** La guarda de
aislamiento (`test_shadow_core_isolation.py`) fija por nombre quién puede importar el puente declarado —hoy
`app.py` y `pilot_acceptance.py`, y nadie más— y comprueba que, cortados los dos cruces declarados, la aplicación
no alcanza el núcleo por ningún camino. Este paquete respeta las dos cosas: usa `pilot_acceptance.Encounter`, que
ya es uno de los dos importadores permitidos y que ya abre la sesión de sombra, y lee de ella **por atributo**
(`enc.shadow`), nunca importando la capa. Cortar los dos cruces vuelve a dejar el núcleo fuera de alcance, con
este paquete cableado a `app.py` y todo.

CÓMO ESTÁ APAGADO. Con `MRS_CANDIDATE_LAB` ausente —todo despliegue ordinario, `demo-estable`, el primer piloto,
cualquier prueba que no la nombre— `app.py` hace **una** consulta del entorno y no importa nada de aquí: el texto
visible del encuentro es, byte a byte, el del árbol base, y eso se mide (`test_candidate_lab.py`), no se promete.
Nombrada, **falla cerrado** ante cada una de sus trece condiciones.

LAS ONCE CONDICIONES DEL ENCARGO, Y DÓNDE SE CUMPLE CADA UNA:

  1. *el mismo núcleo fisiológico* -- `session.LabSession` corre `pilot_acceptance.Encounter`, cuya sesión de
     sombra abre el adaptador registrado de la familia y la primitiva única. Ni un número se calcula aquí.
  2. *reutilizar adaptadores, lector de órdenes e interfaz del encuentro* -- el adaptador registrado
     (`gi_haemorrhage/P3-11`), el lector congelado (`family_parser.parse_family_actions` a través de
     `pilot_acceptance.Encounter.order`, con las dos barreras de `order_pipeline` intactas) y la tabla de
     presentación ya publicada (`development_trajectory.VARIABLES`).
  3. *identificar inequívocamente el candidato y sus parámetros* -- `identity.candidate`: versión y digesto del
     núcleo vivo, **su estado de certificación leído de su propio registro**, el digesto de la capa, el punto de
     parámetros con su procedencia línea por línea, los 78 campos del perfil con su valor y las anclas de llegada.
  4. *procedencia de los observables* -- `bedside.panel`: los 17 campos que el residente ve, cada uno con el motor
     que lo produjo DENTRO del valor, por los portadores que ya existen (`physiology_view.carry`,
     `perfusion_view.carry`). Cuatro clases: del núcleo, otra cantidad, **el núcleo se niega para este perfil**
     (P11-02, las tres del gas, `GI-D3` abierta) y no producido. Un campo que el núcleo no produce nunca se rellena
     en silencio con el heredado. Desde P11-01 la hemoglobina sale de un **canal de estado** que la capa declarada
     publica por minuto, y el **control de la fuente** se lee del registro propio del módulo de enfermedad
     (`session.source_control`), que ningún observable derivado publica. Desde **P11-06** se publican además **los
     efectos** de ese control, campo por campo y con la **misma** procedencia del panel (`source_effect.panel`): la
     capa declarada repite el mismo insumo capturado **sin** el contribuidor de la hemostasia y las dos corridas se
     comparan, de modo que lo que se enseña es lo que **separó** al paciente de su propio curso sin control, y no
     una pendiente con la reanimación dentro. Lo que controlar la fuente **nunca** significa viaja dentro del dato,
     y de los **cinco** desenlaces declarados del procedimiento el laboratorio dice que puede mostrar **uno** y por
     qué los otros cuatro **no tienen observable** aquí.
  5. *reloj fisiológico coherente* -- `session.LabSession.clock_problems`: el minuto del núcleo y el del encuentro
     se comprueban iguales en cada turno, y un retroceso del reloj es una falla que la primitiva ya rechaza.
  6. *intervenciones, reevaluación y revisión posterior* -- `order()`, la relectura del panel tras cada turno y
     `trajectory()` + `coherence()` sobre la trayectoria completa.
  7. *conservar la evidencia de cada trayectoria* -- `evidence`: escritura **atómica y crear-sólo** del expediente
     completo, con el digesto del insumo de repetición de la propia corrida.
  8. *aislado de la versión estable y del piloto* -- la compuerta exige que no haya ninguna otra página docente ni
     el piloto nombrados en el proceso, y rechaza Streamlit Community Cloud y la contraseña compartida.
  9. *no obtener autoridad de producción por estar disponible* -- la compuerta exige que **ninguna** de las cinco
     banderas de autoridad esté nombrada; esta capa no importa `runtime_authority`, no abre ningún sitio, no lee
     ninguna concesión y no escribe en `state["observable"]`.
 10. *no habilitar ni eludir las compuertas de la autoridad real* -- no las toca: `COMMON_CORE_RUNTIME_AUTHORITY`
     sigue en `False` (se **lee** del expediente de la sombra y se exige), `COMMON_VIEW_READERS` sigue vacío y
     `UNROUTED_DOMAIN_READERS_REMAIN` sigue en `True`. El laboratorio **no se añade** a `COMMON_VIEW_READERS`:
     mira el valor del núcleo porque es una página experimental, no porque un lector del encuentro del residente
     haya sido autorizado a verlo.
 11. *la vista previa de certificación no es un interruptor de producción* -- la compuerta rechaza el proceso que
     nombre `MRS_CORE_CERTIFICATION_PREVIEW`: una vista previa de certificación y un entorno con el que se juega
     con pacientes no corren en el mismo proceso.

QUÉ NO HACE. No transfiere ningún dominio, no abre ninguna concesión, no elige ni calibra ningún parámetro, no
cambia lo que ve el residente, no toca la puntuación, no llama a ninguna IA, no toca la red, no inicia el piloto y
no valida clínicamente nada. **Ninguna persona docente ha revisado ninguna trayectoria de este laboratorio.**
"""
from __future__ import annotations

import os
from typing import Any, Mapping

#: La bandera del operador. Sólo del entorno del PROCESO: nombrada en un Secret de Streamlit, se niega.
FLAG = "MRS_CANDIDATE_LAB"
MODE_ON = "on"
# Explicit development-only execution path. The existing "on" mode remains
# the comparison laboratory. This does not grant production or pilot access.
MODE_GI_CORE = "gi-core"
MODES = (MODE_ON, MODE_GI_CORE)
FACULTY_ROLES = ("faculty", "admin")

#: Los dos casos de la familia que el mandato prioriza. No hay un tercero: el adaptador registrado certifica estos.
CASES = ("gi_bleed_57m", "gi_bleed_72f")
FAMILY = "gi_bleed"

#: La sombra tiene que estar encendida: es por ella por donde el núcleo corre.
SHADOW_FLAG = "MRS_PHASE3_SHADOW"
SHADOW_MODE = "shadow_compare"
SHADOW_FAMILIES_FLAG = "MRS_PHASE3_SHADOW_FAMILIES"
OFFLINE_CASES_FLAG = "MRS_OFFLINE_CASES"
#: Dónde se conserva la evidencia de cada trayectoria. Ruta absoluta, fuera del repositorio, escribible.
STORE_FLAG = "MRS_CANDIDATE_LAB_STORE"

#: Las cinco banderas que abren o configuran la AUTORIDAD viva. Ninguna puede estar nombrada en este proceso: el
#: laboratorio no es un camino hacia la autoridad y no comparte proceso con ella.
AUTHORITY_FLAGS = ("MRS_PHASE3_AUTHORITY", "MRS_PHASE3_AUTHORITY_SNAPSHOT", "MRS_PHASE3_AUTHORITY_TONE_SNAPSHOT",
                   "MRS_PHASE3_AUTHORITY_ENVIRONMENT", "MRS_PHASE3_AUTHORITY_STORE",
                   "MRS_PHASE14_SUBSTITUTION")
#: Las otras páginas docentes y el piloto. Un proceso corre una, porque cada una sustituye el tablero de la cuenta.
OTHER_ENVIRONMENTS = ("MRS_FACULTY_DEVELOPMENT_REVIEW", "MRS_PHASE3_GI_PILOT",
                      "MRS_CURRICULUM_CANDIDATE_REVIEW", "MRS_TRAJECTORY_PACKAGE")
#: El piloto con residentes, que sigue pospuesto.
PILOT_FLAGS = ("MRS_PILOT", "MRS_PILOT_RESIDENTS")
#: La vista previa de certificación. No es un interruptor de producción, y por eso no corre en este proceso.
CERTIFICATION_PREVIEW_FLAG = "MRS_CORE_CERTIFICATION_PREVIEW"

#: Cada condición, en el orden en que el rechazo las enumera. `faculty_role` es la única sobre la CUENTA.
CONDITIONS = ("process_flag", "not_in_secrets", "shadow", "shadow_family", "offline_cases", "no_authority_flag",
              "no_other_environment", "no_pilot", "not_certification_preview", "store", "accounts", "faculty_role",
              "not_streamlit_cloud")
CONFIGURATION_CONDITIONS = tuple(name for name in CONDITIONS if name != "faculty_role")
#: Las condiciones que decide **sólo el entorno del proceso**, y que por eso se releen cada vez que el
#: laboratorio avanza un turno: una bandera que cambia después de que la página decidió no deja el encuentro a
#: medias. Las dos de la CUENTA (`accounts`, `faculty_role`), la de los Secrets y la de la nube las decide la
#: página, que es quien tiene a `st` y al contexto de la cuenta delante; el laboratorio no las reevalúa.
PROCESS_CONDITIONS = ("process_flag", "shadow", "shadow_family", "offline_cases", "no_authority_flag",
                      "no_other_environment", "no_pilot", "not_certification_preview", "store")

BANNER = ("CANDIDATE PHYSIOLOGY LAB · faculty-only development environment · the bedside values below are computed "
          "by a CANDIDATE common core that is not certified, not clinically validated and not approved for "
          "residents. Not a resident pilot, not production, not an authority, not an assessment.")
GENERIC_REFUSAL = "This is a faculty development environment. It is not available to this account."
#: Lo que la página dice de sí misma donde se ve, y lo que una prueba exige que diga.
NOT_AN_AUTHORITY = ("Nothing on this page writes a patient's live observable. The production authority gate is "
                    "untouched: COMMON_CORE_RUNTIME_AUTHORITY is False and this environment refuses to run in a "
                    "process that names any authority flag.")


class LabRefused(RuntimeError):
    """Una configuración que no cumple las trece condiciones. El laboratorio no corre a medias."""


def _in_secrets(st: Any, name: str) -> bool:
    """Si la bandera se nombró en los Secrets de Streamlit en vez del entorno del proceso. Ilegible -> se niega.

    La misma disciplina que `runtime_shadow._named_in_secrets`, escrita aquí para no importar la capa de la Fase 3
    (que es justo lo que la guarda de aislamiento mide).
    """
    try:
        return name in st.secrets
    except Exception:
        return False


def _on_cloud() -> bool:
    try:
        from account_portal import _on_streamlit_cloud
        return bool(_on_streamlit_cloud())
    except Exception:
        return True            # no se puede saber: Streamlit Community Cloud se niega, y un «no sé» es un no


def _store_problem(raw: str) -> str | None:
    """Por qué la ruta nombrada para la evidencia no sirve, o `None` cuando sirve. Nunca lanza, nunca crea nada."""
    import os.path
    if not raw:
        return f"{STORE_FLAG} is not named: the evidence of each trajectory has nowhere to be kept"
    if not os.path.isabs(raw):
        return f"{STORE_FLAG} must be an absolute path; it is {raw!r}"
    root = os.path.dirname(os.path.abspath(__file__))
    repository = os.path.dirname(root)
    try:
        resolved = os.path.realpath(raw)
    except Exception:
        return f"{STORE_FLAG} cannot be resolved: {raw!r}"
    if resolved == repository or resolved.startswith(repository + os.sep):
        return f"{STORE_FLAG} is inside the repository ({raw!r}): the evidence is kept outside it"
    if not os.path.isdir(resolved):
        return f"{STORE_FLAG} is not an existing directory: {raw!r}"
    if not os.access(resolved, os.W_OK):
        return f"{STORE_FLAG} is not writable: {raw!r}"
    return None


def _shadow_family_named(raw: str) -> bool:
    """Si la familia del laboratorio sigue viva en la comparación de sombra. Una lista que la deja fuera la apaga."""
    if not raw.strip():
        return True                                   # sin lista, la sombra usa su propio conjunto vivo (GI incluida)
    return FAMILY in {piece.strip() for piece in raw.split(",") if piece.strip()}


def decide(environ: Mapping[str, str] | None = None, *, accounts: bool = False, role: str | None = None,
           on_cloud: bool = False, in_secrets: bool = False) -> dict:
    """La decisión para UNA sesión de este proceso. Nunca lanza. No pedida -> una consulta y nada más."""
    live = os.environ if environ is None else environ
    record = {"record_type": "CANDIDATE_PHYSIOLOGY_LAB_MODE", "flag": FLAG, "requested": False, "enabled": False,
              "conditions": {}, "problems": [], "role": role, "access": "NOT_REQUESTED",
              "configuration_complete": False}
    raw = str(live.get(FLAG, "") or "").strip()
    if not raw:
        return record
    record["requested"] = True
    record["mode"] = raw
    authority = sorted(name for name in AUTHORITY_FLAGS if str(live.get(name, "") or "").strip())
    others = sorted(name for name in OTHER_ENVIRONMENTS if str(live.get(name, "") or "").strip())
    pilots = sorted(name for name in PILOT_FLAGS if str(live.get(name, "") or "").strip())
    store = _store_problem(str(live.get(STORE_FLAG, "") or "").strip())
    conditions = {
        "process_flag": raw in MODES,
        "not_in_secrets": not bool(in_secrets),
        "shadow": str(live.get(SHADOW_FLAG, "") or "").strip() == SHADOW_MODE,
        "shadow_family": _shadow_family_named(str(live.get(SHADOW_FAMILIES_FLAG, "") or "")),
        "offline_cases": str(live.get(OFFLINE_CASES_FLAG, "") or "").strip() == "1",
        "no_authority_flag": not authority,
        "no_other_environment": not others,
        "no_pilot": not pilots,
        "not_certification_preview": not str(live.get(CERTIFICATION_PREVIEW_FLAG, "") or "").strip(),
        "store": store is None,
        "accounts": bool(accounts),
        "faculty_role": str(role or "") in FACULTY_ROLES,
        "not_streamlit_cloud": not bool(on_cloud),
    }
    problems = {
        "process_flag": f"{FLAG} must be exactly one of {MODES!r} in the process environment; it is {raw!r}",
        "not_in_secrets": f"{FLAG} was named in Streamlit Secrets; this environment is named by the operator's "
                          f"process environment and nowhere else",
        "shadow": f"{SHADOW_FLAG} must be {SHADOW_MODE!r}: the candidate core runs through the shadow session, and "
                  f"without it there is no candidate physiology to play with",
        "shadow_family": f"{SHADOW_FAMILIES_FLAG} leaves {FAMILY!r} out of the live shadow comparison",
        "offline_cases": f"{OFFLINE_CASES_FLAG} must be '1': the lab runs authored bank cases only, with no "
                         f"generation and no paid call",
        "no_authority_flag": ("an authority flag is named in this process (" + ", ".join(authority) + "): the lab "
                              "is not a route to the live authority and does not share a process with it"),
        "no_other_environment": ("another faculty or pilot environment is named in this process (" +
                                 ", ".join(others) + "): one process runs one of them"),
        "no_pilot": ("the resident pilot is named in this process (" + ", ".join(pilots) + "): the pilot is "
                     "postponed and the lab is isolated from it"),
        "not_certification_preview": (f"{CERTIFICATION_PREVIEW_FLAG} is named in this process: a certification "
                                      f"preview is not a production switch and does not run beside an environment "
                                      f"that plays with patients"),
        "store": str(store),
        "accounts": "individual accounts are not enabled: faculty-only access cannot be enforced behind a shared "
                    "password",
        "faculty_role": "the signed-in account is not a faculty or administrator account",
        "not_streamlit_cloud": "Streamlit Community Cloud is refused: its instances are not under this operator's "
                               "control",
    }
    record["conditions"] = conditions
    record["problems"] = [f"{name}: {problems[name]}" for name in CONDITIONS if not conditions[name]]
    record["configuration_complete"] = all(conditions[name] for name in CONFIGURATION_CONDITIONS)
    record["enabled"] = all(conditions.values())
    record["access"] = "GRANTED" if record["enabled"] else "REFUSED"
    record["store_path"] = str(live.get(STORE_FLAG, "") or "").strip() if conditions["store"] else None
    return record
