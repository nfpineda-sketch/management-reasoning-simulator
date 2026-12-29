"""Por qué la hemorragia digestiva no respira: no es que nadie eligiera, es que nada lo identifica.

Punto 9 del mandato nocturno del 2026-12-29 aplicado a la decisión que el punto 5 destapó (`TD-613`,
`FD-CONC-07`): identificar la pregunta exacta, investigar su fundamento, medir las alternativas y formular una
recomendación, **sin elegir nada**.

**Corrección importante de `FD-CONC-07`.** Ese hallazgo decía que a GI le faltan «tres magnitudes del perfil de la
familia que nadie ha elegido». Es verdad pero incompleto, y la parte que falta cambia la decisión: **el núcleo ya
analizó este problema para estos dos casos exactos** (`clinical_core/acid_base.py`), y su veredicto es que las
cantidades **no son identificables** desde lo que el caso declara. Nadie las eligió **porque no hay con qué**.

Dos cosas más que el análisis del núcleo ya tenía y que conviene no volver a descubrir:

1. **No son tres números independientes.** La parametrización es `(gain, B, tau)` con
   `deficit_to_acid_gain = B / tau`, donde `B` es la carga en estado estacionario por unidad de déficit sostenido.
   Elegir los tres por separado sería elegir mal: dos de ellos están **acoplados por construcción**.
2. **Los candidatos tienen fundamento declarado**, no son un rango cómodo: `B = A0 / d0` sale del ancla de llegada
   de cada caso; `tau` va de 60 (no más rápido que las constantes de la deuda y el lactato: nada se normaliza al
   instante) a 240 (la regeneración de bicarbonato es más lenta que el aclaramiento de lactato); y las ganancias de
   impulso se construyen para reproducir las frecuencias respiratorias **escritas** de los dos casos (26 y 24).
"""

from __future__ import annotations

import clinical_core.acid_base as ab


def _identifiability():
    return ab.identifiability(ab.arrival_compatibility())


# -- A: el análisis ya existe, y es de estos dos casos -------------------------------------------------------

def test_a1_el_analisis_del_nucleo_es_exactamente_de_los_dos_casos_de_gi():
    assert ab.CASES == ("gi_bleed_57m", "gi_bleed_72f")
    assert ab.AUTHORED_RR == {"gi_bleed_57m": 26.0, "gi_bleed_72f": 24.0}


def test_a2_no_son_tres_numeros_independientes_sino_una_pareja_acoplada():
    """`deficit_to_acid_gain = B / tau`: elegir los tres por separado sería elegir mal."""
    profile = ab.candidate_profile(gain=2.0, b=19.4, tau=120.0)
    assert profile.acid_clearance_tau_min == 120.0
    assert abs(profile.deficit_to_acid_gain - 19.4 / 120.0) < 1e-12
    assert profile.acid_to_drive_gain == 2.0


def test_a3_los_candidatos_tienen_fundamento_declarado_no_un_rango_comodo():
    assert ab.ACID_TAUS == (60.0, 120.0, 240.0)
    assert ab.STEADY_BURDENS == (13.4, 19.4, 28.0)
    assert len(ab.acid_pairs()) == 9
    assert ab.DRIVE_GAINS[0] == 1.0 and ab.DRIVE_GAINS[-1] == 4.0
    source = ab.__doc__ or ""
    assert ab.ACID_TAUS[0] == 60.0  # «no faster than 60»: nada se normaliza al instante
    assert ab.ACID_TAUS[-1] == 240.0  # la regeneración de HCO3 es más lenta que el aclaramiento de lactato


# -- B: el veredicto, medido ----------------------------------------------------------------------------------

def test_b1_seis_cantidades_no_son_identificables_y_solo_una_esta_bien_constrenida():
    ident = _identifiability()
    # La octava clave, `rule`, es texto: la regla congelada del propio análisis, no una cantidad.
    classes = {name: row["class"] for name, row in ident.items() if isinstance(row, dict)}
    assert isinstance(ident["rule"], str) and "Frozen" in ident["rule"]
    non_identifiable = sorted(n for n, c in classes.items() if c == "NON_IDENTIFIABLE")
    well = sorted(n for n, c in classes.items() if c == "WELL_CONSTRAINED")
    assert non_identifiable == ["acid_clearance_tau", "acid_to_drive_gain", "deficit_to_acid_gain",
                                "intrinsic_rr_57m", "intrinsic_rr_72f", "w_efficiency"], classes
    assert well == ["acid_burden"], classes
    assert len(classes) == 7 and len(ident) == 8


def test_b2_el_motivo_de_las_dos_del_perfil_es_el_mismo_y_esta_escrito():
    """No es descuido: **nada observa** lo que pasa después de la llegada, así que `B` y `tau` no dejan huella."""
    ident = _identifiability()
    for name in ("deficit_to_acid_gain", "acid_clearance_tau"):
        assert ident[name]["class"] == "NON_IDENTIFIABLE", name
        assert ident[name]["why"] == "no authored observation after arrival", name


def test_b3_la_carga_de_llegada_si_es_exacta_y_dice_por_que():
    ident = _identifiability()
    why = ident["acid_burden"]["why"]
    assert "exact from the authored HCO3" in why
    assert "nothing authored reads" in why


def test_b4_la_ganancia_de_impulso_admite_las_cinco_candidatas():
    """Las frecuencias escritas de los dos casos **no distinguen** entre las cinco ganancias: la llegada sola no
    identifica el impulso."""
    ident = _identifiability()
    assert ident["acid_to_drive_gain"]["class"] == "NON_IDENTIFIABLE"
    assert tuple(ident["acid_to_drive_gain"]["values"]) == ab.DRIVE_GAINS


# -- C: la recomendación, que no es elegir ----------------------------------------------------------------------

def test_c1_la_decision_no_es_elegir_tres_numeros():
    """Lo que esta prueba fija es la forma de la decisión, no su contenido: **o el caso declara una observación
    posterior a la llegada —un gas, un bicarbonato de control— que identifique `(B, tau)`, o se acepta una región
    con su sensibilidad declarada**. Elegir tres números sin ninguna de las dos cosas sería inventar magnitudes."""
    ident = _identifiability()
    # Ninguna de las dos del perfil se vuelve identificable mirando sólo la llegada.
    assert all(ident[n]["why"] == "no authored observation after arrival"
               for n in ("deficit_to_acid_gain", "acid_clearance_tau"))
    # Y la carga de llegada, que sí es exacta, no las constriñe.
    assert "after arrival it " in ident["acid_burden"]["why"]


def test_c2_nada_de_esto_elige_ni_enciende_nada():
    import runtime_shadow as rs
    import runtime_shadow_families as fam
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    profile = fam.ADAPTERS["gi_bleed"].profile("committed_default")
    # Sigue apagado: esta línea mide, no declara.
    assert profile.deficit_to_acid_gain is None
    assert profile.acid_clearance_tau_min is None
    assert profile.acid_to_drive_gain is None
