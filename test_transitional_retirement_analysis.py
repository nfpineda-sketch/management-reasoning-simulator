"""Qué dependencia transitoria es **redundante** hoy, y cuántas cifras de paciente mueve retirarla.

POR QUÉ EXISTE. El apartado 7 del mandato pide, entre lo que debe seguir corriendo mientras la certificación
trabaja, «retira dependencias transitorias redundantes», y el apartado 10 pide que el informe muestre las
dependencias retiradas. Dos cosas distintas se confunden con facilidad bajo esa frase, y confundirlas hace que un
retiro parezca barato cuando es una decisión clínica:

* una **dependencia transitoria redundante** es ANDAMIAJE: código que existía para sostener algo mientras se
  construía y que hoy **vuelve a declarar** lo que el núcleo común ya posee. Retirarla no cambia ninguna cifra, y
  ésa es la prueba de que era redundante, no un argumento a favor de retirarla;
* una **dependencia fisiológica heredada** es el motor heredado calculando algo que el núcleo todavía no gobierna.
  Retirar una de ésas exige que el núcleo tenga **autoridad** sobre esa fila, y hoy no la tiene:
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el linaje activo está en `CANDIDATE`. Ésas **no se tocan aquí**.

La prueba de que un retiro es seguro NO es que las pruebas pasen: es que **ninguna cifra de ningún paciente se
mueva**. Por eso este módulo no mide código, mide pacientes: reconstruye la capa tal como estaba —con sus números
escritos a mano— y compara, hoja por hoja, las cifras que los pacientes del banco producen.

QUÉ HACE, en cuatro preguntas con evidencia del árbol:

1. **¿Qué vuelve a declarar la capa transitoria de lo que el núcleo ya posee?** Por AST y por valor, nunca por
   impresión. Es el quinto modo de volverse un segundo motor que `test_phase6_transition_analysis` enumera
   —«que recalcule física que el núcleo ya calcula, en vez de leerla»— y que, medido el 2026-12-31, era el **único
   de los cinco sin detector**: los otros cuatro tienen el suyo en `transition_problems()`.
2. **¿Qué declara dos veces la propia capa?** Una magnitud provisional declarada en dos módulos es andamiaje por la
   misma razón: el día que una decisión docente la elija habría que acertarle a las dos.
3. **¿Cuántas cifras mueve retirarla?** Reconstruyendo el estado anterior y comparando, no prometiendo.
4. **¿Qué queda, y qué lo bloquea?** Con la clase de cada cosa dicha, para que no se cuente como retirable lo que es
   una decisión clínica.

QUÉ NO HACE. No promueve ninguna enmienda, no certifica nada, no edita `clinical_core/`, no toca el lector, ni las
concesiones, ni las instantáneas, no amplía ninguna autoridad y no retira ninguna dependencia fisiológica heredada.
"""
from __future__ import annotations

import ast
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CAPA = "phase6_mechanisms"
NUCLEO = "clinical_core"

#: Las dos clases, y qué hace falta para retirar una de cada una. La diferencia no es de tamaño: es de quién decide.
CLASSES = {
    "TRANSITIONAL_REDUNDANT": {
        "what": "andamiaje de la capa transitoria que vuelve a declarar lo que el núcleo común ya posee",
        "proof_of_redundancy": "retirarla no mueve ninguna cifra de ningún paciente del banco",
        "who_decides": "nadie: es una decisión técnica reversible, y la medición es la que la autoriza",
    },
    "LEGACY_PHYSIOLOGICAL": {
        "what": "el motor heredado calculando algo que el núcleo todavía no gobierna",
        "proof_of_redundancy": "no la hay: retirarla CAMBIA la cifra, porque nadie más la produce",
        "who_decides": ("una decisión docente, y antes de ella la certificación del linaje y la autoridad en tiempo "
                        "de ejecución, que sigue en False"),
    },
}

#: Las cuatro cosas que `PHASE2_AMENDMENT_6_CONDUCTION.md` §6 declara que el núcleo ya cubre del bloqueo
#: estructural. Para cada una, si la capa la **lee** del núcleo o la **vuelve a declarar**. Lo segundo es lo que este
#: ciclo retira; lo primero ya estaba bien.
CONDUCTION_COVERAGE = {
    "el deterioro de un bloqueo declarado": {
        "core": "clinical_core.conduction.STRUCTURAL_BLOCK_DECLARED / STRUCTURAL_BLOCK_NOT_DECLARED",
        "layer_was": "phase6_mechanisms.bradycardia declaraba 1.0 y 0.0 por su cuenta",
        "layer_now": "READS",
    },
    "el código de ritmo del bloqueo completo": {
        "core": "clinical_core.state.RhythmCode.COMPLETE_AV_BLOCK",
        "layer_was": "la capa nombra la cadena y construye el RhythmCode del núcleo con ella",
        "layer_now": "READS",
    },
    "el factor de gasto": {
        "core": "clinical_core.collapse_architecture.AVB.output_factor",
        "layer_was": "la capa nunca lo declaró: `rhythm_after` arrastra el del ritmo que recibe",
        "layer_now": "READS",
    },
    "el escape del propio paciente": {
        "core": "clinical_core.conduction.escape_rate_bpm",
        "layer_was": "phase6_mechanisms.bradycardia.sustained_rate_bpm reescribía la precedencia",
        "layer_now": "READS",
    },
}

#: El censo de retiros de este ciclo. Una fila por cosa retirada o medida, con su clase, su estado y lo que la
#: bloquea cuando no se retira. Una fila sin `blocked_by` y sin retirar sería una fila que miente.
RETIREMENTS: dict = {
    "bradycardia.STRUCTURAL_BLOCK_NONE": {
        "kind": "A_MAGNITUDE",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "clinical_core.conduction.STRUCTURAL_BLOCK_NOT_DECLARED",
        "status": "RETIRED",
        "what_was_retired": "la DECLARACIÓN del número, no la vía estructural",
        "figures_moved": 0,
        "blocked_by": (),
    },
    "bradycardia.STRUCTURAL_BLOCK_DECLARED": {
        "kind": "A_MAGNITUDE",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "clinical_core.conduction.STRUCTURAL_BLOCK_DECLARED",
        "status": "RETIRED",
        "what_was_retired": "la DECLARACIÓN del número, no la vía estructural",
        "figures_moved": 0,
        "blocked_by": (),
    },
    "bradycardia.sustained_rate_bpm: la precedencia del escape declarado": {
        "kind": "A_RULE",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "clinical_core.conduction.escape_rate_bpm",
        "status": "RETIRED",
        "what_was_retired": ("la regla «el escape del paciente manda», que el núcleo posee desde la Enmienda 6; el "
                             "respaldo del testigo NO se retira, porque delegarlo movería LOW y CENTER_REFERENCE"),
        "figures_moved": 0,
        "blocked_by": (),
    },
    "arrival_deficit.ML_EQ_PER_ML_LOST": {
        "kind": "A_MAGNITUDE",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "phase6_mechanisms.haemorrhage.ML_EQ_PER_ML_LOST",
        "status": "RETIRED",
        "what_was_retired": ("la SEGUNDA declaración de la magnitud provisional de la que habla `TD-585`: el dueño "
                             "es otro módulo de la misma capa, no el núcleo"),
        "figures_moved": 0,
        "blocked_by": (),
    },
    "arrival_deficit.SENSITIVITY_WITNESSES": {
        "kind": "A_MAGNITUDE",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "phase6_mechanisms.haemorrhage.SENSITIVITY_WITNESSES",
        "status": "RETIRED",
        "what_was_retired": "la segunda declaración de los tres testigos de sensibilidad de esa misma magnitud",
        "figures_moved": 0,
        "blocked_by": (),
    },
    "arrival_deficit.SWITCH": {
        "kind": "A_RULE",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "phase6_mechanisms.haemorrhage.SWITCH",
        "status": "RETIRED",
        "what_was_retired": "la segunda declaración del nombre del interruptor, que ya era el mismo literal",
        "figures_moved": 0,
        "figures_moved_is_vacuous": ("es un NOMBRE, no una magnitud: ninguna cifra de ningún paciente puede depender "
                                     "de él, así que el cero de esta fila no lo prueba la comparación —medido: "
                                     "cambiarlo mueve 0 cifras igual que no cambiarlo— sino el hecho de que no "
                                     "entra en ningún cálculo. Se declara en vez de contarlo como evidencia"),
        "blocked_by": (),
    },
    "bradycardia: la vía estructural entera": {
        "kind": "A_MECHANISM",
        "class": "TRANSITIONAL_REDUNDANT",
        "owner": "clinical_core.conduction",
        "status": "MEASURED_RETIRABLE_BUT_NOT_RETIRED",
        "what_was_retired": ("nada: lo que se entrega es la medición. Sacar la vía de la capa es el paso 4 de "
                             "`CONDUCTION_RETIREMENT` y sus pasos 1 a 3 no están dados"),
        "figures_moved": 0,
        "blocked_by": ("`PHASE2_AMENDMENT_6` sigue `CANDIDATE`: el paso 1 del plan dice que mientras el registro lo "
                       "diga no se retira nada",
                       "`conduction_block_rule` sigue UNSET y que un adaptador registrado la declare es una decisión "
                       "docente",
                       "ninguna persona docente ha revisado todavía a los cuatro pacientes completos de la familia: "
                       "`MECHANISM_ITINERARY` lo nombra como el paso que falta"),
    },
    "las dependencias fisiológicas heredadas": {
        "kind": "A_MECHANISM",
        "class": "LEGACY_PHYSIOLOGICAL",
        "owner": "family_engine.py, que sigue siendo la única autoridad en tiempo de ejecución",
        "status": "NOT_RETIRABLE",
        "what_was_retired": "nada, y no es de esta línea: retirarlas exige autoridad, no una medición",
        "figures_moved": None,
        "blocked_by": ("`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
                       "el linaje activo está en `CANDIDATE`, así que la compuerta rechaza el núcleo activo",
                       "`TD-830`: la cifra publicada mide EJECUCIÓN de módulos raíz, no fisiología, y clasificarlos "
                       "uno a uno es la frontera que el mandato reserva a la revisión clínica humana"),
    },
}


# -- 1 · qué vuelve a declarar la capa de lo que el núcleo ya posee -------------------------------------------------

def _is_a_magnitude(valor) -> bool:
    """Si un literal declara una **magnitud**: un número, o una tupla o lista plana de números.

    Dónde se pone el límite, y por qué ahí. **Fuera** quedan las tuplas de cadenas, porque son vocabulario y no
    cantidades: `WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")` está declarada en **9** módulos del árbol —el
    núcleo entre ellos— y contarla haría que el detector señalara una convención del proyecto en vez de una copia de
    física. **Fuera** quedan también los diccionarios anidados de testigos, que son tablas de candidatos y cuya
    comparación entre capas produciría más ruido que señal. **Dentro** quedan las tuplas planas de números, y esto
    importa: así es como se declaran los tres testigos de sensibilidad de una magnitud, y una magnitud declarada dos
    veces lo está igual de mal venga sola o venga con sus tres testigos. Medido: sin esta extensión el detector no
    veía la segunda declaración de `SENSITIVITY_WITNESSES`, que era una de las dos del déficit de llegada.
    """
    if isinstance(valor, bool):
        return False
    if isinstance(valor, (int, float)):
        return True
    if isinstance(valor, (tuple, list)) and valor:
        return all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in valor)
    return False


def _module_constants(path: Path) -> dict:
    """Las constantes que declaran una **magnitud** en el nivel de módulo, por AST. Una mención no es una declaración.

    Por AST y no por texto porque un módulo puede nombrar un número en una docstring sin declararlo, y porque lo que
    importa es dónde se **escribe** el valor, no dónde se menciona.
    """
    salida = {}
    for nodo in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(nodo, ast.Assign) and len(nodo.targets) == 1 and isinstance(nodo.targets[0], ast.Name):
            try:
                valor = ast.literal_eval(nodo.value)
            except Exception:
                continue                                   # lo que no es un literal no es una declaración de número
            if _is_a_magnitude(valor):
                salida[nodo.targets[0].id] = tuple(valor) if isinstance(valor, list) else valor
    return salida


def _package_constants(paquete: str, raiz: Path | None = None) -> dict:
    raiz = raiz or AQUI
    return {ruta.stem: _module_constants(ruta)
            for ruta in sorted((raiz / paquete).glob("*.py")) if ruta.stem != "__init__"}


def restated_core_magnitudes(raiz: Path | None = None) -> list:
    """Las magnitudes que la capa transitoria **vuelve a declarar** y el núcleo común ya declara.

    El criterio es nombre Y valor: un número igual con otro nombre puede ser una coincidencia —60 minutos de
    encuentro no son el curso de la migración del asma— y un nombre igual con otro valor es una contradicción que
    esta función también devuelve, porque es peor que una copia.

    Medido así porque un `import` no basta: la capa puede importar el núcleo y aun así escribir el número otra vez,
    que es exactamente lo que `phase6_mechanisms/bradycardia.py` hacía con las dos constantes del bloqueo.
    """
    capa, nucleo = _package_constants(CAPA, raiz), _package_constants(NUCLEO, raiz)
    hallazgos = []
    for modulo, constantes in sorted(capa.items()):
        for nombre, valor in sorted(constantes.items()):
            for modulo_del_nucleo, del_nucleo in sorted(nucleo.items()):
                if nombre not in del_nucleo:
                    continue
                hallazgos.append({
                    "layer": f"{CAPA}.{modulo}.{nombre}",
                    "core": f"{NUCLEO}.{modulo_del_nucleo}.{nombre}",
                    "layer_value": valor,
                    "core_value": del_nucleo[nombre],
                    "same_value": del_nucleo[nombre] == valor,
                })
    return hallazgos


def duplicated_layer_magnitudes(raiz: Path | None = None) -> list:
    """Las magnitudes que la propia capa declara **dos veces**, con el mismo nombre, en dos módulos distintos.

    Andamiaje por la misma razón que la anterior y con un riesgo propio: aquí no hay un dueño externo que arbitre,
    así que dos declaraciones del mismo número pueden divergir sin que nada las compare.
    """
    capa = _package_constants(CAPA, raiz)
    por_nombre: dict = {}
    for modulo, constantes in sorted(capa.items()):
        for nombre, valor in sorted(constantes.items()):
            por_nombre.setdefault(nombre, []).append((modulo, valor))
    return [{"name": nombre, "declared_in": [m for m, _ in filas],
             "values": [v for _, v in filas],
             "same_value": len({v for _, v in filas}) == 1}
            for nombre, filas in sorted(por_nombre.items()) if len(filas) > 1]


def restatement_problems(raiz: Path | None = None) -> list:
    """El detector del quinto modo de volverse un segundo motor. Lista vacía = la capa lee en vez de recalcular.

    Es la guarda que faltaba: los otros cuatro modos que `WHAT_WOULD_MAKE_IT_AN_ENGINE` enumera ya tenían el suyo en
    `transition_problems()`, y éste estaba enunciado y sin medir.
    """
    problemas = []
    for fila in restated_core_magnitudes(raiz):
        clase = "RESTATES_A_CORE_MAGNITUDE" if fila["same_value"] else "CONTRADICTS_A_CORE_MAGNITUDE"
        problemas.append(f"{clase}: {fila['layer']} = {fila['layer_value']!r} frente a {fila['core']} = "
                         f"{fila['core_value']!r}")
    for fila in duplicated_layer_magnitudes(raiz):
        clase = "DECLARED_TWICE_IN_THE_LAYER" if fila["same_value"] else "DECLARED_TWICE_AND_DIVERGENT"
        problemas.append(f"{clase}: {fila['name']} en {', '.join(fila['declared_in'])} = {fila['values']!r}")
    return problemas


#: Lo que el detector deja fuera **a propósito**, con el caso real que lo justifica. Un detector sin esta lista
#: parece que no vio nada; con ella se sabe qué no mira y por qué.
WHAT_THE_DETECTOR_DOES_NOT_COUNT = (
    ("un vocabulario compartido: `WITNESS_NAMES = ('LOW', 'CENTER_REFERENCE', 'HIGH')` está declarado en 9 módulos "
     "del árbol, el núcleo entre ellos, y no es una cantidad"),
    ("una coincidencia de valor con otro significado: `phase6_mechanisms.lactate.INCONSISTENT_TODAY` vale lo mismo "
     "que `clinical_core.gi_reference.GI_CASES` —los dos casos de GI— y no es una copia: una lista dice qué casos "
     "son inconsistentes HOY y la otra qué casos son de esa familia. Por eso el criterio es nombre Y valor"),
    ("una copia RENOMBRADA: el criterio por nombre no la ve nunca, y por eso existe el segundo eje "
     "`reads_its_owner()`, que exige identidad de objeto para los pares declarados a mano (TD-1850)"),
    "un diccionario anidado de testigos: es una tabla de candidatos, y compararla entre capas sería ruido",
)


# -- 2 · que lo retirado se LEE de su dueño, por identidad y no por igualdad ---------------------------------------

def reads_its_owner() -> dict:
    """Para cada cosa retirada, si el valor de la capa **es** el del dueño o sólo se le parece.

    La identidad es la prueba de que el número ya no se declara aquí: dos literales iguales son iguales y no son el
    mismo objeto, así que un `is` distingue «lo lee» de «lo volvió a escribir con el mismo valor».
    """
    import phase6_mechanisms.arrival_deficit as adf
    import phase6_mechanisms.bradycardia as mech
    import phase6_mechanisms.haemorrhage as hem
    from clinical_core import conduction as x6

    pares = {
        "bradycardia.STRUCTURAL_BLOCK_NONE": (mech.STRUCTURAL_BLOCK_NONE, x6.STRUCTURAL_BLOCK_NOT_DECLARED),
        "bradycardia.STRUCTURAL_BLOCK_DECLARED": (mech.STRUCTURAL_BLOCK_DECLARED, x6.STRUCTURAL_BLOCK_DECLARED),
        "arrival_deficit.ML_EQ_PER_ML_LOST": (adf.ML_EQ_PER_ML_LOST, hem.ML_EQ_PER_ML_LOST),
        "arrival_deficit.SENSITIVITY_WITNESSES": (adf.SENSITIVITY_WITNESSES, hem.SENSITIVITY_WITNESSES),
        "arrival_deficit.SWITCH": (adf.SWITCH, hem.SWITCH),
    }
    return {nombre: {"is_the_owners": de_la_capa is del_dueno, "equal": de_la_capa == del_dueno,
                     "value": de_la_capa}
            for nombre, (de_la_capa, del_dueno) in pares.items()}


def the_rule_is_read() -> dict:
    """Que la precedencia del escape se **lee** del núcleo: la rama declarada da lo que el núcleo da, y la rama sin
    declarar sigue siendo del testigo de la capa, que el núcleo no tiene.

    Las dos mitades importan. Si sólo se comprobara la primera, delegar también el respaldo parecería correcto y
    movería dos cifras; si sólo se comprobara la segunda, la regla podría seguir reescrita aquí sin que se notara.
    """
    import phase6_mechanisms.bradycardia as mech
    from clinical_core import conduction as x6
    declarada = {w: (mech.sustained_rate_bpm(75.0, "complete_block", w, declared_escape_bpm=32.0),
                     x6.escape_rate_bpm(32.0)["rate_bpm"]) for w in sorted(mech.CONDUCTION_WITNESSES)}
    sin_declarar = {w: (mech.sustained_rate_bpm(75.0, "complete_block", w),
                        x6.escape_rate_bpm(None)["rate_bpm"]) for w in sorted(mech.CONDUCTION_WITNESSES)}
    return {
        "declared_branch_matches_the_core": all(a == b for a, b in declarada.values()),
        "declared_branch": declarada,
        "fallback_is_the_layers_witness_not_the_cores_reference": sin_declarar,
        "witnesses_whose_fallback_differs_from_the_core": sorted(w for w, (a, b) in sin_declarar.items() if a != b),
    }


# -- 3 · las cifras de los pacientes, antes y después, reconstruyendo el antes --------------------------------------

#: Lo que la capa declaraba antes de este retiro, escrito como estaba. Reponerlo es lo que hace que el «antes» sea
#: medible dentro del árbol en vez de una fotografía que hay que creerse.
WHAT_THE_LAYER_DECLARED_BEFORE = {
    ("phase6_mechanisms.bradycardia", "STRUCTURAL_BLOCK_NONE"): 0.0,
    ("phase6_mechanisms.bradycardia", "STRUCTURAL_BLOCK_DECLARED"): 1.0,
    ("phase6_mechanisms.arrival_deficit", "ML_EQ_PER_ML_LOST"): 1.0,
    ("phase6_mechanisms.arrival_deficit", "SENSITIVITY_WITNESSES"): (0.7, 1.0, 1.3),
    ("phase6_mechanisms.arrival_deficit", "SWITCH"): "haemorrhage_declared_deficit",
}


def bank_figures() -> dict:
    """Las cifras que los pacientes del banco producen hoy, por las tres capas que este retiro toca.

    No es una fotografía guardada: se deriva del árbol cada vez. Lo que se compara son las hojas, y se cuentan, para
    que «ninguna cifra se movió» sea un número y no una impresión.
    """
    import clinical_cases as cc
    import phase5_families.bradycardia as fam
    import phase6_mechanisms.arrival_deficit as adf
    import phase6_mechanisms.bradycardia as mech
    import phase6_mechanisms.haemorrhage as hem

    salida: dict = {"bradycardia_bank": {}, "layer_mechanism": {}, "declared_deficit": {}}
    for case_id in fam.CASES:
        salida["bradycardia_bank"][case_id] = {
            w: {"conduction": dict(fam.conduction_reading(case_id, witness=w)),
                "sustained": dict(fam.sustained_reading(case_id, witness=w))}
            for w in sorted(mech.CONDUCTION_WITNESSES)}
    for w in sorted(mech.CONDUCTION_WITNESSES):
        salida["layer_mechanism"][w] = {
            "impairment_k": [mech.conduction_impairment(k, 0.0, w) for k in (2.0, 4.0, 5.5, 7.0, 9.0)],
            "impairment_structural": [mech.conduction_impairment(4.0, 0.0, w, s) for s in (0.0, 0.25, 0.5, 1.0)],
            "sustained_declared": [mech.sustained_rate_bpm(75.0, s, w, declared_escape_bpm=32.0)
                                   for s in mech.CONDUCTION_STATES],
            "sustained_undeclared": [mech.sustained_rate_bpm(75.0, s, w) for s in mech.CONDUCTION_STATES],
            "available_reserve": [mech.available_reserve_bpm(60.0, 160.0, None, s, 0.0, w)
                                  for s in mech.CONDUCTION_STATES],
        }
    from clinical_core.derived import CoreProfile
    perfil = CoreProfile()
    for familia, variantes in sorted(dict(adf.families_that_declare()).items()):
        for case_id in sorted(variantes):
            variante = next(v for v in cc.FAMILIES[familia]["variants"] if str(v["id"]) == str(case_id))
            salida["declared_deficit"][case_id] = {
                "arrival_deficit": adf.sensitivity(variante, perfil, 0.5),
                "haemorrhage": hem.sensitivity(variante, perfil, 0.5),
                "deficit_ml": [adf.deficit_ml(f) for f in (0.1, 0.18, 0.2, 0.26)],
            }
    return salida


def gi_trajectories() -> list:
    """Los dos pacientes de la familia migrada, sesenta minutos: 61 derivadas, 61 estados y el digesto.

    Es el precedente que el proyecto usa para medir una invariancia sobre pacientes. Aquí se espera que **también el
    digesto** sea idéntico, y eso es una diferencia con una enmienda: una enmienda cambia el digesto porque cubre el
    perfil y el perfil gana un campo; un retiro en la capa transitoria no toca el perfil, así que si el digesto se
    moviera habría tocado el núcleo sin decirlo.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration
    adaptador = rsf.ADAPTERS["gi_bleed"].witness("CENTER_REFERENCE")
    salida = []
    for case_id in adaptador.cases:
        trayectoria = integration.run(adaptador.anchors(case_id, rsf.COMMITTED), (), 60,
                                      adaptador.profile(rsf.COMMITTED))
        salida.append({"case_id": case_id, "digest": trayectoria.digest(),
                       "derived": [str(fila) for fila in trayectoria.derived()],
                       "states": [str(fila) for fila in trayectoria.states]})
    return salida


def differences(antes, despues, camino: str = "") -> list:
    """Las hojas en que dos lecturas difieren, con su ruta. Vacía = ninguna cifra se movió."""
    if type(antes) is not type(despues):
        return [f"{camino}: tipo {type(antes).__name__} -> {type(despues).__name__}"]
    if isinstance(antes, dict):
        difs = []
        for clave in sorted(set(antes) | set(despues)):
            if clave not in antes:
                difs.append(f"{camino}.{clave}: AÑADIDO")
            elif clave not in despues:
                difs.append(f"{camino}.{clave}: BORRADO")
            else:
                difs += differences(antes[clave], despues[clave], f"{camino}.{clave}")
        return difs
    if isinstance(antes, (list, tuple)):
        if len(antes) != len(despues):
            return [f"{camino}: longitud {len(antes)} -> {len(despues)}"]
        difs = []
        for i, (a, b) in enumerate(zip(antes, despues)):
            difs += differences(a, b, f"{camino}[{i}]")
        return difs
    return [] if antes == despues else [f"{camino}: {antes!r} -> {despues!r}"]


def leaves(lectura) -> int:
    """Cuántas hojas se comparan. Un conteo que nadie mira convierte «0 diferencias» en una frase vacía."""
    if isinstance(lectura, dict):
        return sum(leaves(v) for v in lectura.values())
    if isinstance(lectura, (list, tuple)):
        return sum(leaves(v) for v in lectura)
    return 1


#: Las funciones que llevan la magnitud **horneada en su valor por omisión**, con la posición del argumento. Hallado
#: al construir el control positivo y no al razonarlo: un `setattr` sobre el módulo no mueve ni una cifra de estas
#: funciones, porque Python ata el valor por omisión cuando **define** la función, no cuando la llama. Reponer sólo
#: el atributo habría dado «0 cifras movidas» por una razón que no es la que el retiro afirma, y el control positivo
#: lo habría dicho —como lo dijo—.
DEFAULTS_THAT_CARRY_THE_MAGNITUDE = {
    ("phase6_mechanisms.arrival_deficit", "ML_EQ_PER_ML_LOST"): (
        ("phase6_mechanisms.arrival_deficit", "deficit_ml", -1),
        ("phase6_mechanisms.arrival_deficit", "reference_preload_fraction", -1),
        ("phase6_mechanisms.arrival_deficit", "anchors_with_the_declared_deficit", -1),
    ),
    ("phase6_mechanisms.bradycardia", "STRUCTURAL_BLOCK_NONE"): (
        ("phase6_mechanisms.bradycardia", "conduction_impairment", -1),
    ),
}


def with_the_old_declarations(valores=None):
    """Un contexto que repone en la capa los números que declaraba antes, y los quita al salir.

    Con `valores=None` repone los de verdad —y entonces las cifras tienen que ser **idénticas**—; con otros repone
    unos distintos, que es el control positivo: si las cifras no se movieran con un número distinto, la comparación
    no estaría midiendo nada.

    Repone **dos** cosas por magnitud: el atributo del módulo y el valor por omisión ya atado de las funciones que lo
    llevan horneado. Sin lo segundo la reposición es incompleta y el cero que mide no dice lo que parece decir.
    """
    import contextlib
    import importlib

    @contextlib.contextmanager
    def _contexto():
        reponer = dict(WHAT_THE_LAYER_DECLARED_BEFORE if valores is None else valores)
        previos, defectos = {}, []
        try:
            for (modulo, nombre), valor in reponer.items():
                mod = importlib.import_module(modulo)
                previos[(modulo, nombre)] = getattr(mod, nombre)
                setattr(mod, nombre, valor)
                for donde, funcion, posicion in DEFAULTS_THAT_CARRY_THE_MAGNITUDE.get((modulo, nombre), ()):
                    objeto = getattr(importlib.import_module(donde), funcion)
                    if funcion == "anchors_with_the_declared_deficit":
                        anteriores = dict(objeto.__kwdefaults__ or {})
                        defectos.append((objeto, "__kwdefaults__", anteriores))
                        objeto.__kwdefaults__ = dict(anteriores, ml_eq_per_ml_lost=valor)
                        continue
                    anteriores = tuple(objeto.__defaults__ or ())
                    defectos.append((objeto, "__defaults__", anteriores))
                    nuevos = list(anteriores)
                    nuevos[posicion] = valor
                    objeto.__defaults__ = tuple(nuevos)
            yield
        finally:
            for objeto, atributo, anteriores in reversed(defectos):
                setattr(objeto, atributo, anteriores)
            for (modulo, nombre), valor in previos.items():
                setattr(importlib.import_module(modulo), nombre, valor)

    return _contexto()


def figure_movement(valores=None) -> dict:
    """Cuántas cifras de paciente mueve el retiro, medido reponiendo el estado anterior y comparando."""
    with with_the_old_declarations(valores):
        antes = {"bank": bank_figures(), "gi": gi_trajectories()}
    despues = {"bank": bank_figures(), "gi": gi_trajectories()}
    difs = differences(antes, despues)
    return {"leaves_compared": leaves(antes), "figures_moved": len(difs), "where": difs,
            "derived_rows": sum(len(t["derived"]) for t in antes["gi"]),
            "state_rows": sum(len(t["states"]) for t in antes["gi"]),
            "digests": [t["digest"] for t in antes["gi"]],
            "digests_unchanged": [t["digest"] for t in antes["gi"]] == [t["digest"] for t in despues["gi"]]}


# -- 3b · por qué la cifra heredada no se mueve, medido y no supuesto ----------------------------------------------

#: La cifra que el apartado 10 pide —«dependencias fisiológicas heredadas retiradas»— es **0 de 26**, y su fuente es
#: la fila homónima de `docs/PHASE12_GI_EFFECTIVE_MATRIX.md` §8, derivada de
#: `test_phase12_gi_matrix_analysis.legacy_dependencies()`. Las 26 son **las filas de esa matriz**, no mecanismos
#: sueltos: los 17 campos del laboratorio más los nueve dominios fisiológicos de GI.
#:
#: Que no se mueva **no es desidia de una noche**: son tres hechos, cada uno comprobable por separado, y ninguno de
#: los tres se arregla midiendo mejor.
WHY_THE_LEGACY_FIGURE_CANNOT_MOVE = {
    "the_figure": "0 de 26",
    "the_denominator": ("las 26 filas de la matriz efectiva de GI: 17 campos del laboratorio y 9 dominios "
                        "fisiológicos, no 26 mecanismos sueltos"),
    "the_source": ("docs/PHASE12_GI_EFFECTIVE_MATRIX.md §8, fila «mecanismos heredados retirados», derivada de "
                   "test_phase12_gi_matrix_analysis.legacy_dependencies()"),
    "facts": (
        ("la autoridad ESCRIBE ENCIMA y no SUSTITUYE: `runtime_authority.AuthoritySite._reassertion` vuelve a poner "
         "la presión comprometida sobre el refresco del motor, así que un encuentro sin autoridad vuelve a ver el "
         "mecanismo heredado entero. Retirar el mecanismo no es dejar de escribir sobre él"),
        ("los lectores heredados que un encuentro real EJECUTA viven en módulos sellados: `family_engine.py` y "
         "`clinical_cases.py`, que son exactamente los que el proyecto declara intocables. Retirar uno exigiría "
         "editarlos"),
        ("el núcleo no tiene autoridad sobre ninguna de las 26 filas: `COMMON_CORE_RUNTIME_AUTHORITY` es `False` y "
         "el linaje activo está en `CANDIDATE`, de modo que la compuerta rechaza el núcleo activo"),
    ),
    "what_would_move_it": ("certificar el linaje, conceder autoridad sobre una fila, y entonces una decisión docente "
                           "sobre si la autoridad sustituye al mecanismo en vez de escribir encima. Las tres son "
                           "decisiones, no mediciones"),
    "what_this_line_did_instead": ("retirar las seis dependencias transitorias redundantes, que es la otra clase y "
                                   "la única que una medición autoriza"),
    "do_not_reinterpret": ("`TD-830` ya midió que esta cifra cuenta EJECUCIÓN y no fisiología. Reinterpretarla para "
                           "que suba sería cambiar lo que mide, no retirar nada"),
}


def legacy_figure_facts() -> dict:
    """Los tres hechos, comprobados contra el árbol en vez de citados."""
    import runtime_authority as ra
    import runtime_shadow as rs
    import test_phase6_transition_analysis as tr
    fuente = (AQUI / "runtime_authority.py").read_text(encoding="utf-8")
    return {
        "overwrites_not_replaces": "_reassertion" in fuente and "def _reassertion" in fuente,
        "authority_domain_is_pressure_only": tuple(sorted(ra.AUTHORITY_DOMAIN)),
        "sealed_modules_hold_the_executed_readers": tuple(
            nombre for nombre in tr.NEVER_TOUCHED if nombre in ("family_engine.py", "clinical_cases.py")),
        "runtime_authority_flag": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        "active_lineage_is_certified": _lineage_ok(),
    }


def _lineage_ok():
    """Si la compuerta del linaje acepta el núcleo activo. Se lee del mismo sitio que la lee el tiempo de ejecución.

    Bajo la vista previa de certificación esto devuelve `True`, y debe hacerlo: la vista previa existe justamente
    para medir qué pasaría si estuviera certificado. La prueba que lo usa no exige `False`, exige que el hecho sea
    el que el árbol diga, porque una guarda que exigiera `False` se pondría roja bajo la vista previa sin que nada
    estuviera mal.
    """
    import runtime_shadow_evidence as ev
    return ev.core_lineage_ok()


# -- 4 · el conteo que el apartado 10 pide, con las dos clases separadas --------------------------------------------

def counts() -> dict:
    """Cuántas se retiraron, cuántas quedan y de qué clase es cada cosa. Sin mezclar las dos clases."""
    por_estado: dict = {}
    for nombre, fila in RETIREMENTS.items():
        por_estado.setdefault(fila["status"], []).append(nombre)
    redundantes = [n for n, f in RETIREMENTS.items() if f["class"] == "TRANSITIONAL_REDUNDANT"]
    return {
        "transitional_redundant": {
            "retired": sorted(n for n in redundantes if RETIREMENTS[n]["status"] == "RETIRED"),
            "measured_retirable_but_not_retired": sorted(
                n for n in redundantes if RETIREMENTS[n]["status"] == "MEASURED_RETIRABLE_BUT_NOT_RETIRED"),
        },
        "legacy_physiological": {
            "retired": [],
            "not_retirable": sorted(n for n, f in RETIREMENTS.items() if f["class"] == "LEGACY_PHYSIOLOGICAL"),
            "why": CLASSES["LEGACY_PHYSIOLOGICAL"]["who_decides"],
        },
        "by_status": {k: sorted(v) for k, v in sorted(por_estado.items())},
    }


def summary() -> dict:
    """Todo junto, para informar sin recalcularlo."""
    return {
        "classes": CLASSES,
        "retirements": RETIREMENTS,
        "counts": counts(),
        "restatement_problems": restatement_problems(),
        "what_the_detector_does_not_count": WHAT_THE_DETECTOR_DOES_NOT_COUNT,
        "reads_its_owner": reads_its_owner(),
        "the_rule_is_read": the_rule_is_read(),
        "conduction_coverage": CONDUCTION_COVERAGE,
        "why_the_legacy_figure_cannot_move": WHY_THE_LEGACY_FIGURE_CANNOT_MOVE,
        "legacy_figure_facts": legacy_figure_facts(),
        "this_is_not": ("una promoción", "una certificación", "una validación clínica", "una autoridad nueva",
                        "un retiro de ninguna dependencia fisiológica heredada"),
    }
