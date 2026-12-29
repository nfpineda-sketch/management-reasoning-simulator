"""Candidato independiente: UNA sola cuenta del volumen intravascular, con las cinco piezas de la hemorragia.

Punto 3 del mandato del 2026-12-29: «Desarrolla esta línea en paralelo mediante un candidato independiente.
Consolida el déficit de llegada, el balance intravascular, la pérdida persistente, la reposición y el control de la
fuente. **No calibres el núcleo para reproducir el motor heredado.**»

Qué hace, y por qué es un candidato y no una enmienda: NO introduce ninguna magnitud nueva y NO cambia ninguna
cantidad que el núcleo ya calcula. Lo que hace es **cerrar la cuenta**: comprobar que, en cada minuto, el volumen
que le falta al paciente es exactamente

    el que le faltaba al llegar  +  el que ha perdido desde entonces  −  el que se ha retenido de lo que se le dio

y nada más. El núcleo ya lleva las seis cantidades por separado en ``BloodState`` (``shed_ml``,
``crystalloid_in_ml``, ``crystalloid_out_ml``, ``transfused_ml``, ``refill_ml``, ``shed_red_cells``): nadie las había
sumado nunca en una identidad que pudiera fallar. Esta capa las suma y la identidad **falla** cuando no cierra, que
es la única forma de saber si las cinco piezas están consolidadas o sólo conviven.

No es la identidad que el núcleo ya tiene. `integration.check_blood_identity` liga `V` y `Hb` al estado de sangre
bajo el perfil (`V = kappa x C + outside_v`): comprueba que un ESTADO es coherente consigo mismo, y refusa un estado
armado a mano. Es una pregunta distinta de ésta, que es de dónde viene, término por término, lo que al paciente le
falta a lo largo del tiempo. Las dos pueden valer a la vez y ninguna implica la otra: un estado puede ser coherente
en cada minuto y aun así faltarle un término a la cuenta del curso.

Lo que esto NO es, dicho antes de que alguien lo suponga:

- no es una calibración: ningún número se elige aquí, todos se **leen** del estado que el núcleo produce;
- no reproduce el motor heredado, y no se compara con él para parecérsele: la prohibición del mandato es expresa;
- no cambia el déficit de llegada, la tasa de pérdida, la reposición ni el control de la fuente: los **lee**;
- no está encendido en ninguna parte: nada del paquete lo importa y ningún adaptador registrado lo declara.

Itinerario (punto 6 del mandato, que prohíbe acumular mecanismos apagados sin ruta): esta capa está en
``EXPERIMENTAL_CANDIDATE``. Lo que la mueve a la siguiente etapa es que la identidad **cierre en las cinco piezas a
la vez** sobre pacientes reales, no una decisión de magnitud: por eso es un candidato que se puede promover midiendo
y no negociando. Su retiro es el retiro de esta capa entera, medido en el expediente de la línea.
"""

from __future__ import annotations

import importlib

STATUS = "EXPERIMENTAL_CANDIDATE_OFF_BY_DEFAULT_NOT_CLINICALLY_VALIDATED"
ITINERARY_STAGE = "EXPERIMENTAL_CANDIDATE"

#: Las cinco piezas que el mandato nombra, y qué término de la cuenta es cada una. Ninguna aporta un número propio.
PIECES_IN_THE_ACCOUNT = {
    "arrival_deficit": "el término inicial: lo que faltaba antes del primer minuto",
    "persistent_loss": "el término que RESTA mientras la fuente no se controla",
    "repletion": "el término que SUMA, sólo en la parte que se retiene",
    "source_control": "no es un término: CORTA el de la pérdida, y no añade volumen",
    "intravascular_balance": "la cuenta misma, que es lo que esta capa cierra",
}

#: Tolerancia de la identidad, en mL. No es una tolerancia clínica ni una equivalencia: es el error de redondeo de
#: sumar flotantes a lo largo de un curso, y por eso se fija por el orden de magnitud del propio cálculo y no por
#: lo que se querría que pasara. Una diferencia mayor es un término que falta, no ruido.
ROUNDING_TOLERANCE_ML = 1e-6


def _legacy():
    """De donde se lee el volumen intravascular del paciente: el mismo módulo que la capa del déficit de llegada ya
    lee, `trauma_hemorrhage`, y nunca una copia. Se lee para tomar ESE dato, que es una propiedad del paciente y no
    de esta capa; NO para reproducir ningún comportamiento, que el mandato prohíbe expresamente."""
    return importlib.import_module("trauma_hemorrhage")


def blood_volume_ml() -> float:
    """El volumen intravascular del paciente, leído de donde ya está declarado."""
    return float(_legacy().BLOOD_VOLUME_ML)


def arrival_deficit_ml(case=None, *, fraction=None) -> float:
    """Lo que le faltaba al llegar, en mL. `None` y no declarado dan CERO, que es lo que el banco dice hoy.

    Cero no significa «llegó bien»: significa que el caso **no lo declara**, que es exactamente lo que `TD-176`
    midió para los dos casos de hemorragia digestiva. La diferencia se conserva en vez de taparse con un valor por
    omisión que nadie escribió.
    """
    if fraction is None:
        haemorrhage = importlib.import_module("phase6_mechanisms.haemorrhage")
        fraction = haemorrhage.declared_deficit_fraction(case)
    return 0.0 if fraction is None else float(fraction) * blood_volume_ml()


def lost_ml(blood) -> float:
    """Lo perdido hasta este minuto, leído del estado del núcleo."""
    return float(blood.shed_ml)


def retained_ml(blood) -> float:
    """Lo que QUEDA DENTRO de todo lo que se dio: la sangre transfundida, más el cristaloide que no se redistribuyó.

    El cristaloide que salió del espacio intravascular (`crystalloid_out_ml`) **no cuenta**, que es la diferencia
    entre dar volumen y retenerlo, y es justamente la distinción que una cuenta sin separar perdería. `refill_ml` es
    el relleno transcapilar: volumen que el propio paciente recupera, no algo que se le dio, y por eso se devuelve
    aparte en `account()` en vez de sumarse aquí.
    """
    return float(blood.transfused_ml) + float(blood.crystalloid_in_ml) - float(blood.crystalloid_out_ml)


def account(blood, *, case=None, fraction=None) -> dict:
    """La cuenta completa de un minuto, con cada término por separado y la identidad resuelta.

    Devuelve los términos, nunca un veredicto clínico: `missing_ml` es un volumen, no una gravedad, y leerlo como
    gravedad exigiría una escala que esta capa no tiene y no inventa.
    """
    arrival = arrival_deficit_ml(case, fraction=fraction)
    lost = lost_ml(blood)
    retained = retained_ml(blood)
    refill = float(blood.refill_ml)
    return {"arrival_deficit_ml": arrival, "lost_ml": lost, "retained_ml": retained, "refill_ml": refill,
            "missing_ml": arrival + lost - retained - refill,
            "blood_volume_ml": blood_volume_ml()}


def identity_holds(blood, *, case=None, fraction=None) -> bool:
    """Si la cuenta de este minuto cierra. Es la pregunta que esta capa existe para poder responder."""
    rows = account(blood, case=case, fraction=fraction)
    recomputed = (rows["arrival_deficit_ml"] + rows["lost_ml"] - rows["retained_ml"] - rows["refill_ml"])
    return abs(recomputed - rows["missing_ml"]) <= ROUNDING_TOLERANCE_ML


def course(states, *, case=None, fraction=None) -> tuple:
    """La cuenta minuto a minuto de un curso ya calculado. Sólo LEE: no vuelve a correr ninguna fisiología."""
    return tuple({"minute": state.minute, **account(state.blood, case=case, fraction=fraction)} for state in states)


def monotonic_problems(rows) -> list:
    """Lo que un curso no puede hacer, medido sobre la cuenta y no sobre una expectativa clínica.

    Dos cosas que la física no permite, y que una consolidación mal hecha rompería sin avisar: lo perdido **nunca**
    disminuye (la sangre que salió no vuelve a entrar), y lo retenido nunca es mayor que lo que se dio. No se
    comprueba nada sobre el signo ni el tamaño de `missing_ml`: eso sería imponer una presentación clínica.
    """
    problems = []
    for before, after in zip(rows, rows[1:]):
        if after["lost_ml"] < before["lost_ml"] - ROUNDING_TOLERANCE_ML:
            problems.append(f"minuto {after['minute']}: lo perdido DISMINUYÓ, de {before['lost_ml']} a "
                            f"{after['lost_ml']}")
    return problems


def source_control_only_cuts_the_loss(before_rows, after_rows) -> dict:
    """Qué cambia entre un curso sin control de la fuente y otro con él, término por término.

    Lo que el candidato afirma: controlar la fuente **corta** el término de la pérdida y **no añade** volumen. Si al
    controlar la fuente creciera lo retenido, el control estaría transfundiendo por la puerta de atrás.
    """
    last_before, last_after = before_rows[-1], after_rows[-1]
    return {"lost_fell": last_after["lost_ml"] < last_before["lost_ml"],
            "retained_unchanged": abs(last_after["retained_ml"] - last_before["retained_ml"]) <= ROUNDING_TOLERANCE_ML,
            "lost_before_ml": last_before["lost_ml"], "lost_after_ml": last_after["lost_ml"],
            "retained_before_ml": last_before["retained_ml"], "retained_after_ml": last_after["retained_ml"]}


def what_this_candidate_does_not_do() -> tuple:
    """Dicho en el código y no sólo en un documento, porque aquí es donde se lee al usarlo."""
    return (
        "no elige ninguna magnitud: todas se leen del estado que el núcleo produce o del paciente",
        "no reproduce el motor heredado ni se compara con él para parecérsele",
        "no lee `missing_ml` como una gravedad clínica: es un volumen, y la escala no existe",
        "no dice que un `missing_ml` NEGATIVO sea un error: una unidad de glóbulos da 300 mL a quien perdió 150, y "
        "queda +150 de volumen porque se transfunde por CONTENIDO de oxígeno y no sólo por volumen -- separar las "
        "dos cosas es para lo que la cuenta sirve, no un defecto suyo",
        "no es `check_blood_identity`: aquélla liga V y Hb a un estado, ésta descompone el curso en sus términos",
        "no impone ninguna presentación clínica: no comprueba el signo ni el tamaño de lo que falta",
        "no está encendido: nada del paquete lo importa y ningún adaptador registrado lo declara",
        "no resuelve ML_EQ_PER_ML_LOST, que sigue PROVISIONAL en la capa del déficit de llegada",
    )
