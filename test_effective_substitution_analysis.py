"""La SUSTITUCION efectiva, medida: quien escribe cada dominio transferido, en que orden, y que pasa si el nucleo no escribe.

QUE PREGUNTA CONTESTA ESTA CAPA
===============================
La matriz de GI (`test_phase12_gi_matrix_analysis.matrix()`) dice, en las 26 filas, que **ningun** mecanismo heredado
se ha retirado, y dice por que:

    «donde hay autoridad, esta ESCRIBE ENCIMA del refresco del motor (`runtime_authority.AuthoritySite._reassertion`)
    y no lo sustituye»

Este modulo es la **medicion** de esa frase y de su reparacion. No lee la fuente para adivinarlo: abre la pagina real
con la configuracion de desarrollo autorizada de la autoridad viva de presion de GI, recorre un encuentro completo y
cuenta, con una **traza de ejecucion**, cada escritura del dominio transferido y de donde vino.

LO QUE ESTE MODULO NO HACE
==========================
No calcula fisiologia, no elige ninguna magnitud, no amplia ninguna autoridad, no persiste nada fuera del directorio
temporal que la propia prueba crea y no cambia lo que ve un residente. Ninguna de sus configuraciones es validacion
clinica. Es solo lectura sobre el simulador: abre una sesion real, la avanza y mide.

LAS TRES PREGUNTAS, Y POR QUE SON TRES
======================================
1. **Donde escribe el motor heredado** el dominio transferido, cuantas veces por turno, y donde repone la autoridad.
   Se mide con un envoltorio de `family_engine._surface` y de `AuthoritySite._reassertion` que cuenta **llamadas
   reales**, no coincidencias de texto.
2. **Si la escritura heredada deja de aterrizar** cuando la capa de sustitucion esta puesta, y si el residente ve lo
   mismo. Lo segundo importa tanto como lo primero: una sustitucion que cambia el numero en pantalla no esta
   demostrando que el nucleo ya lo producia.
3. **El control negativo**: con el nucleo impedido de escribir, que queda en el estado. Es el unico experimento que
   distingue sustituir de corregir, porque hoy el valor aparece igual --lo calculo el motor heredado--.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import re
from typing import Any, Callable, Mapping, Sequence

RAIZ = pathlib.Path(__file__).resolve().parent

#: Los dos casos de la familia con autoridad viva de desarrollo. Son los unicos que la concesion nombra.
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: Los tres campos del dominio transferido vivo.
DOMAIN = ("sbp", "dbp", "map")

#: El recorrido. Un encuentro completo tal como un residente lo hace: una pregunta (tiempo clinico), una espera, una
#: accion sin fisiologia, una transfusion y otra espera. Cubre las DOS rutas por las que el reloj se mueve.
SCRIPT = (("question", None),
          ("wait10", "Reassess in 10 minutes."),
          ("iv_line", "Place an IV line."),
          ("blood", "Transfuse 2 units of packed red cells."),
          ("wait20", "Reassess in 20 minutes."))

# =================================================================================================================
# 1 · lo que la fuente declara: los sitios heredados del dominio transferido
# =================================================================================================================
#: Una escritura del dominio en el observable del estado, tal como el motor heredado la hace.
_WRITE = re.compile(r"""o\.update\(\s*sbp=|o\[["']sbp["']\]\s*=|o\.update\(.*\bmap=""")
#: Una LECTURA del dominio desde el estado (no de una variable local).
_READ = re.compile(r"""(?:observable["'\]\)\s,]*\s*\)?\s*)?(?:\.get\(\s*["'](?:sbp|dbp|map)["']|\[["'](?:sbp|dbp|map)["']\])""")


def legacy_write_sites(module: str = "family_engine.py") -> dict:
    """Los sitios del motor heredado que ESCRIBEN el dominio transferido en `state["observable"]`.

    Es una cota, no un grafo: lo que vale como evidencia es `traza_de_un_turno`, que cuenta llamadas reales. Esto
    solo dice que el sitio es **uno** y cual es, que es lo que hace posible medirlo.
    """
    source = (RAIZ / module).read_text(encoding="utf-8")
    lineas = [index + 1 for index, line in enumerate(source.splitlines()) if _WRITE.search(line)]
    return {"module": module, "write_lines": lineas, "sites": len(lineas),
            "the_one_site": "family_engine.py::_surface" if module == "family_engine.py" else module}


def legacy_reads_of_the_domain(module: str = "family_engine.py") -> dict:
    """Donde el motor heredado LEE el dominio transferido **del estado**, que es lo que la sustitucion le entrega.

    Importa por dos razones opuestas y las dos medidas:

    * donde el motor lee el dominio DEL ESTADO, la sustitucion hace que lea el numero del nucleo: el nucleo gobierna
      esas lecturas sin que nadie edite el motor;
    * donde el motor usa su propia variable local dentro de `_surface` --la escalera del estado mental, el ancla del
      nivel de presion--, la sustitucion **no** alcanza: sigue siendo influencia heredada indirecta, declarada en
      `TD-2052` y no reparada.
    """
    source = (RAIZ / module).read_text(encoding="utf-8")
    rows = []
    for index, line in enumerate(source.splitlines(), start=1):
        if _READ.search(line) and not _WRITE.search(line):
            rows.append({"line": index, "text": line.strip()[:150]})
    return {"module": module, "reads": len(rows), "rows": rows}


# =================================================================================================================
# 2 · la sesion real: la pagina, la configuracion de desarrollo autorizada y el recorrido completo
# =================================================================================================================
class Counters:
    """Lo que de verdad ocurrio dentro de un recorrido, contado en las llamadas y no en el texto."""

    def __init__(self) -> None:
        self.surface_calls = 0
        self.reassertions = 0
        self.authority_minutes = 0
        self.core_writes = 0

    def to_dict(self) -> dict:
        return {"legacy_surface_calls": self.surface_calls, "authority_reassertions": self.reassertions,
                "authority_minute_calls": self.authority_minutes, "authority_prepared_states": self.core_writes}


@contextlib.contextmanager
def instrumented(monkeypatch: Any, *, core_writes_nothing: bool = False):
    """Cuenta las llamadas reales del motor heredado y de la autoridad durante un recorrido.

    `core_writes_nothing` es el **rompedor declarado** del control negativo: la autoridad no prepara ningun estado,
    que es exactamente «el nucleo no escribe». No toca la fisiologia ni el nucleo: solo impide la escritura.
    """
    import family_engine as fe
    import runtime_authority as ra
    counters = Counters()
    original_surface, original_reassert, original_minute = fe._surface, ra.AuthoritySite._reassertion, ra.AuthoritySite.minute

    def surface(state: Any) -> Any:
        counters.surface_calls += 1
        return original_surface(state)

    def reassertion(self: Any, after: Mapping, minute: int) -> Any:
        out = original_reassert(self, after, minute)
        counters.reassertions += int(out is not None)
        return out

    def minute(self: Any, *args: Any, **kwargs: Any) -> Any:
        # `*args`: la ruta del par y el sitio del par la llaman con `route` POSICIONAL
        # (`runtime_authority_pair.py`, `runtime_pair_site.py`), y una firma con nombres fijos
        # rompia esa llamada en silencio. Medido: con la firma estrecha, el primer turno del recorrido
        # cerraba con `LEGACY_LEAKED` y la causa no era la sustitucion.
        counters.authority_minutes += 1
        if core_writes_nothing:
            return None
        out = original_minute(self, *args, **kwargs)
        counters.core_writes += int(out is not None)
        return out

    monkeypatch.setattr(fe, "_surface", surface)
    monkeypatch.setattr(ra.AuthoritySite, "_reassertion", reassertion)
    monkeypatch.setattr(ra.AuthoritySite, "minute", minute)
    yield counters


def drive(monkeypatch: Any, store: Any, *, mode: str | None, case: str = CASES[0],
          script: Sequence = SCRIPT, core_writes_nothing: bool = False, steps: int | None = None,
          tolerate_a_broken_page: bool = False) -> dict:
    """UN recorrido completo por las pantallas reales, con la configuracion de desarrollo autorizada.

    `mode` es el de `substitution_site` (`None` = la bandera no esta puesta, que es el arbol tal como estaba).
    Devuelve, por paso: lo que el estado del motor tiene en el dominio, que campos estan PRESENTES, los minutos que
    la autoridad comprometio, si se detuvo, y la traza que la capa de sustitucion publico de ese turno.
    """
    import runtime_authority as ra
    import substitution_site as sub
    import test_phase3_pair_page as page

    def _flag() -> None:
        if mode:
            monkeypatch.setenv(sub.FLAG, mode)
        else:
            monkeypatch.delenv(sub.FLAG, raising=False)

    with instrumented(monkeypatch, core_writes_nothing=core_writes_nothing) as counters:
        _flag()
        at = page._open(monkeypatch, case, shadow=True, dry=False, authority=pathlib.Path(store) / "authority")
        _flag()                                                      # `_open` limpia el entorno: la bandera vuelve
        trail = [_step(at, "arrival", None)]
        broke = None
        for index, (label, text) in enumerate(tuple(script)[: steps if steps is not None else len(script)]):
            try:
                if text is None:
                    page._ask(at)
                else:
                    page._order(at, text)
            except AssertionError as problem:
                if not tolerate_a_broken_page:
                    raise
                # El recorrido se MIDE hasta donde llega: una pagina que se rompe es evidencia, no un fallo del arnes.
                broke = {"step": label, "detail": str(problem)[:300],
                         "page_exception": [str(item.value)[:200] for item in at.exception]}
                break
            trail.append(_step(at, label, sub.report_of(at.session_state)))
        site = at.session_state.get(ra.SITE_KEY)
        return {"case": case, "mode": mode or "off", "core_writes_nothing": bool(core_writes_nothing),
                "trail": trail, "counters": counters.to_dict(), "broke": broke,
                "committed": list(site.minutes_committed) if site is not None else [],
                "halted": bool(site.halted) if site is not None else None,
                "halt_reason": (site.halt_reason if site is not None and site.halted else ""),
                "screen": page._screen(at), "at": at}


def _step(at: Any, label: str, report: Mapping | None) -> dict:
    import runtime_authority as ra
    observable = dict((at.session_state["state"].get("observable") or {}))
    site = at.session_state.get(ra.SITE_KEY)
    return {"step": label,
            "point": {name: observable.get(name) for name in DOMAIN},
            "present": [name for name in DOMAIN if name in observable],
            "minute": int(at.session_state["state"].get("sim_time", 0) or 0),
            "committed": list(site.minutes_committed) if site is not None else [],
            "halted": bool(site.halted) if site is not None else None,
            "report": dict(report) if report else None}


def verdicts(run: Mapping) -> list:
    """Los veredictos de cierre de turno que la capa publico, en orden. `None` donde no se instalo."""
    return [((step.get("report") or {}).get("verdict") if step.get("report") else None)
            for step in run["trail"][1:]]


def refusals(run: Mapping) -> int:
    """Cuantas escrituras heredadas del dominio transferido NO aterrizaron en todo el recorrido."""
    return sum(int(((step.get("report") or {}).get("legacy_writes_refused") or 0)) for step in run["trail"][1:])


def refusal_rows(run: Mapping) -> list:
    """La traza de ejecucion completa: cada escritura heredada rechazada, con el sitio que la intento."""
    return [row for step in run["trail"][1:] for row in ((step.get("report") or {}).get("refused") or [])]


def points(run: Mapping) -> list:
    return [dict(step["point"]) for step in run["trail"]]


def presence(run: Mapping) -> list:
    return [list(step["present"]) for step in run["trail"]]


# =================================================================================================================
# 3 · la comparacion que importa: el mismo recorrido con y sin la capa
# =================================================================================================================
def point_on_the_screen(run: Mapping) -> dict:
    """Si la presion del ultimo paso LLEGA al texto que el residente lee. Se mide con el `at` vivo, aqui.

    Es la mitad que el mandato pide aparte --«el valor producido por el nucleo llega a la pantalla y no vuelve a ser
    sobrescrito silenciosamente»--: que la escritura heredada no aterrice no demuestra todavia que lo que queda se
    vea.
    """
    punto = run["trail"][-1]["point"]
    texto = f"{punto.get('sbp')}/{punto.get('dbp')}"
    return {"looked_for": texto, "found": texto in (run.get("screen") or ""),
            "screen_characters": len(run.get("screen") or "")}


def comparison(monkeypatch: Any, store: Any, *, case: str = CASES[0], modes: Sequence = ("off", "substitute")) -> dict:
    """El MISMO recorrido bajo cada modo. Lo que se compara es el estado del paciente paso a paso, no un resumen."""
    runs = {}
    for name in modes:
        runs[name] = drive(monkeypatch, pathlib.Path(store) / name, mode=None if name == "off" else name, case=case)
    base = runs[modes[0]]
    return {"case": case,
            "runs": {name: {k: v for k, v in run.items() if k not in ("at", "screen")} for name, run in runs.items()},
            "same_points": {name: points(run) == points(base) for name, run in runs.items()},
            "same_committed": {name: run["committed"] == base["committed"] for name, run in runs.items()},
            "counters": {name: run["counters"] for name, run in runs.items()},
            "refusals": {name: refusals(run) for name, run in runs.items()},
            "point_on_the_screen": {name: point_on_the_screen(run) for name, run in runs.items()}}


def summary(comparado: Mapping) -> dict:
    """Las cuatro cifras del titular, derivadas de la comparacion y no escritas a mano."""
    off, on = comparado["counters"].get("off", {}), comparado["counters"].get("substitute", {})
    return {"legacy_surface_calls_off": off.get("legacy_surface_calls"),
            "legacy_surface_calls_on": on.get("legacy_surface_calls"),
            "legacy_domain_writes_that_landed_on": 0 if comparado["refusals"].get("substitute") else None,
            "legacy_domain_writes_refused_on": comparado["refusals"].get("substitute"),
            "authority_reassertions_off": off.get("authority_reassertions"),
            "authority_reassertions_on": on.get("authority_reassertions"),
            "the_resident_sees_the_same": comparado["same_points"].get("substitute"),
            "the_authority_commits_the_same_minutes": comparado["same_committed"].get("substitute")}


# =================================================================================================================
# 4 · el control negativo: si el nucleo no escribe, el valor no aparece
# =================================================================================================================
#: Los tres brazos del control. Se corren sobre el MISMO rompedor: la autoridad no prepara ningun estado.
ARM_OFF, ARM_SUBSTITUTE, ARM_WITHHELD = "off", "substitute", "withheld"
ARMS = (ARM_OFF, ARM_SUBSTITUTE, ARM_WITHHELD)

#: Lo que cada brazo DEMUESTRA, que no es lo mismo en los tres.
WHAT_EACH_ARM_PROVES = {
    ARM_OFF: ("hoy, sin la capa, el valor aparece igual: el motor heredado lo calculo y lo escribio, asi que la "
              "autoridad solo lo estaba CORRIGIENDO. Es el estado que el mandato prohibe contabilizar como "
              "integracion fisiologica"),
    ARM_SUBSTITUTE: ("con la capa, el valor que queda NO es el que el motor heredado calculo en este turno: es el "
                     "ultimo que el nucleo escribio. La escritura heredada no aterriza"),
    ARM_WITHHELD: ("con la capa en el modo del control, si el nucleo no escribe el campo **no aparece**. Es la "
                   "unica forma de distinguir sustituir de corregir, y es la que el mandato pide"),
}


def negative_control(monkeypatch: Any, store: Any, *, case: str = CASES[0], steps: int = 1) -> dict:
    """Los tres brazos del control negativo, en la pagina real, con el nucleo impedido de escribir.

    El rompedor es declarado y acotado: `AuthoritySite.minute` no prepara ningun estado. Nada mas se toca -- ni la
    fisiologia, ni el nucleo, ni el motor heredado, ni la concesion.
    """
    arms = {}
    for arm in ARMS:
        run = drive(monkeypatch, pathlib.Path(store) / f"nc-{arm}", mode=None if arm == ARM_OFF else arm,
                    case=case, core_writes_nothing=True, steps=steps)
        arms[arm] = {"point": run["trail"][-1]["point"], "present": run["trail"][-1]["present"],
                     "arrival": run["trail"][0]["point"], "committed": run["committed"],
                     "counters": run["counters"], "verdicts": verdicts(run),
                     "minute": run["trail"][-1]["minute"],
                     "the_domain_has_a_value": any(value is not None for value in run["trail"][-1]["point"].values()),
                     "the_value_moved_from_the_arrival": run["trail"][-1]["point"] != run["trail"][0]["point"]}
    return {"case": case, "breaker": "AuthoritySite.minute prepares no state (the core writes nothing)",
            "arms": arms, "what_each_arm_proves": dict(WHAT_EACH_ARM_PROVES),
            # HALLAZGO declarado, no supuesto: comparar los NUMEROS de los dos primeros brazos **no** distingue
            # sustituir de corregir. En el primer turno pueden coincidir --el motor heredado no mueve la presion en
            # esos minutos y la media sale de la misma formula--, y han coincidido al medirlo. Por eso el control
            # necesita el TERCER brazo: lo que distingue es la AUSENCIA del campo, no su valor.
            "numbers_alone_distinguish_off_from_substitute":
                arms[ARM_OFF]["point"] != arms[ARM_SUBSTITUTE]["point"],
            "what_distinguishes": "the absence of the field in the withheld arm, never the number",
            "the_control_distinguishes": (arms[ARM_OFF]["the_domain_has_a_value"]
                                          and not arms[ARM_WITHHELD]["the_domain_has_a_value"])}


def the_legacy_engine_cannot_run_without_the_domain(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """Que le pasa al encuentro cuando el dominio transferido NO esta en el estado. Medido, no supuesto.

    Es la cara dura del hallazgo de `legacy_reads_of_the_domain`: con el nucleo impedido de escribir y el modo del
    control puesto, el primer turno cierra sin presion --que es lo que el control pide-- y el **segundo** no puede
    correr: `family_engine._surface` deriva `state["hidden"]["effective_map"]` de `o["map"]` y levanta `KeyError`.

    Esto NO se repara en esta etapa: queda declarado (`TD-2053`). Lo que demuestra es que el motor heredado sigue
    acoplado al dominio transferido por una LECTURA del estado, y que retirar esa lectura es trabajo de la etapa que
    retire el mecanismo, no de la que invierte el orden de la escritura.
    """
    run = drive(monkeypatch, pathlib.Path(store) / "cannot-run", mode=ARM_WITHHELD, case=case,
                core_writes_nothing=True, steps=2, tolerate_a_broken_page=True)
    return {"case": case, "broke_at": (run["broke"] or {}).get("step"),
            "page_exception": (run["broke"] or {}).get("page_exception"),
            "the_first_turn_closed_without_the_domain": run["trail"][-1]["present"] == [],
            "the_second_turn_could_not_run": run["broke"] is not None,
            "why": ("family_engine._surface deriva state['hidden']['effective_map'] de o['map'] y la clave ya no "
                    "esta: el motor heredado LEE el dominio transferido del estado"),
            "declared_as": "TD-2053", "repaired_here": False}


# =================================================================================================================
# 5 · la cifra de la matriz, recomputada contra el arbol actual
# =================================================================================================================
def matrix_rows_the_substitution_touches() -> dict:
    """Las filas de la matriz de GI cuyo motivo de «no retirado» es EXACTAMENTE la sobrescritura.

    No actualiza la cifra: la **mide**. El mandato lo dice con estas palabras: «No las actualices sin evidencia de
    integracion efectiva». Lo que esta funcion entrega es de que filas hablaria esa evidencia.
    """
    import test_phase12_gi_matrix_analysis as gi
    mx = gi.matrix()
    rows = []
    for row in mx["rows"]:
        cell = row["cells"].get("que_dependencias_heredadas_persisten") or {}
        rows.append({"key": row["row"].get("key") or row["row"].get("domain"),
                     "kind": row["row"].get("kind"),
                     "overwritten_not_replaced": bool(cell.get("overwritten_not_replaced_in_this_row")),
                     "retired": bool(cell.get("the_legacy_mechanism_was_retired")),
                     "legacy_site": cell.get("the_legacy_site_that_produces_it")})
    return {"total_rows": len(rows),
            "rows_whose_reason_is_the_overwrite": sum(1 for row in rows if row["overwritten_not_replaced"]),
            "rows_retired": sum(1 for row in rows if row["retired"]),
            "rows_in_the_live_domain": [row["key"] for row in rows if row["key"] in DOMAIN],
            "rows": rows}


def record(comparado: Mapping, control: Mapping) -> dict:
    """El registro que la documentacion de esta etapa cita. Derivado, nunca escrito a mano."""
    return {"record_type": "PHASE14_EFFECTIVE_SUBSTITUTION_MEASUREMENT",
            "is_not": ["una validacion clinica", "una revision docente", "una ampliacion de autoridad",
                       "una certificacion", "una actualizacion de la cifra de la matriz"],
            "legacy_write_sites": legacy_write_sites(),
            "legacy_reads_of_the_domain": legacy_reads_of_the_domain()["reads"],
            "summary": summary(comparado),
            "negative_control": {"breaker": control["breaker"],
                                 "the_control_distinguishes": control["the_control_distinguishes"],
                                 "arms": {name: {k: v for k, v in arm.items() if k != "counters"}
                                          for name, arm in control["arms"].items()}},
            "matrix": {k: v for k, v in matrix_rows_the_substitution_touches().items() if k != "rows"}}
