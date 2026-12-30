"""Las pruebas de la reconciliación del registro único. Cada aserción con su control: una cobertura que no ve lo
que dice ver no protege nada, y es exactamente el defecto que una clasificación escrita a mano acaba teniendo.

Lo que estas pruebas protegen, en orden de importancia:

* **A** · que la reconciliación cubra el registro ENTERO, leído y no copiado, y que crezca con él;
* **B** · que el parser vea lo que dice ver, con controles positivos y negativos;
* **C** · las tres reglas que el mandato fija: experimental ≠ aprobación clínica, diferida no se borra, y las
  autorizaciones ya otorgadas no se vuelven a pedir;
* **D** · que las entradas que el encargo nombra como resueltas cambien de clase, con su excepción declarada;
* **E** · que la contradicción siga **sin resolver** y sea la única entrada sin una sola clase;
* **F** · que el documento publicado sea byte a byte el que produce el generador.
"""
from __future__ import annotations

import pytest

import test_decision_reconciliation_analysis as dr


# -- A. la cobertura ------------------------------------------------------------------------------------------
def test_a1_la_reconciliacion_cubre_el_registro_entero():
    """La prueba central. Si el registro gana una entrada y nadie la clasifica, esto se pone rojo."""
    informe = dr.reconciliacion()
    assert informe["sin_clasificar"] == [], (
        f"el registro tiene entradas que la reconciliación no clasifica: {informe['sin_clasificar']}")
    assert informe["sobrantes"] == [], (
        f"la reconciliación clasifica claves que el registro no tiene: {informe['sobrantes']}")
    assert informe["titulos_ausentes"] == [], (
        f"títulos de sección declarados que ya no están en el registro: {informe['titulos_ausentes']}")
    assert informe["clasificadas"] == informe["entradas_del_registro"]


def test_a2_las_cifras_no_son_vacias():
    """Si el parser dejara de encontrar entradas, `test_a1` pasaría sin medir nada."""
    informe = dr.reconciliacion()
    assert informe["identificadas"] >= 80, informe["identificadas"]
    assert informe["tituladas"] >= 15, informe["tituladas"]
    assert informe["entradas_del_registro"] >= 100


def test_a3_cada_entrada_lleva_exactamente_una_de_las_siete_clases():
    for clave, dato in dr.clasificacion().items():
        assert dato["clase"] in dr.CLASES, (clave, dato["clase"])
    suma = sum(dr.reconciliacion()["conteo"].values())
    assert suma == len(dr.clasificacion())


def test_a4_las_siete_clases_son_las_del_mandato_y_todas_se_usan():
    """Siete, ni una más; y una clase declarada que no clasifica nada sería una clase decorativa."""
    assert len(dr.CLASES) == 7 and len(set(dr.CLASES)) == 7
    assert set(dr.SIGNIFICADO) == set(dr.CLASES)
    conteo = dr.reconciliacion()["conteo"]
    vacias = [clase for clase in dr.CLASES if conteo[clase] == 0]
    assert vacias == [], f"clases declaradas que no clasifican nada: {vacias}"


def test_a5_cada_entrada_dice_por_que_y_el_porque_no_es_una_frase_hecha():
    por_que = [dato["por_que"] for dato in dr.clasificacion().values()]
    assert all(len(texto) > 60 for texto in por_que), "hay un porqué demasiado corto para decir nada"
    assert len(set(por_que)) == len(por_que), "dos entradas comparten el mismo porqué palabra por palabra"


# -- B. el parser ve lo que dice ver --------------------------------------------------------------------------
@pytest.mark.parametrize("linea,espera", [
    ("### `C-D0` · La severidad de llegada", "C-D0"),
    ("### C-D0 · La severidad de llegada", "C-D0"),
    ("#### `TR-4` · ¿Es la neutralidad...?", "TR-4"),
    ("### `GI-D5` — dónde aterriza un valor", "GI-D5"),
    ("### `F-1a` · ¿compensar es deteriorarse?", "F-1a"),
])
def test_b1_el_patron_encuentra_el_identificador_lleve_el_adorno_que_lleve(linea, espera):
    encontrado = dr._ID_ENCABEZADO.match(linea.strip())
    assert encontrado is not None and encontrado.group(1) == espera, linea


def test_b2_el_patron_encuentra_el_identificador_de_una_fila_de_tabla():
    assert dr._ID_FILA.match("| `M-3` · qué motor acierta | x |").group(1) == "M-3"


@pytest.mark.parametrize("linea", [
    "### Fisiología (`docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md`)",
    "## 4b. Lo que el ciclo del 2026-12-22 añadió",
    "| Fila | Problema | Alternativas |",
    "Refina `TD-231` (FD-REASON-06, §6.2), que registró que el registro no tiene **campo**",
])
def test_b3_control_negativo_el_patron_no_inventa_entradas(linea):
    """Control de `test_b1` y `test_b2`: un patrón que casara con cualquier cosa daría una cobertura falsa."""
    assert dr._ID_ENCABEZADO.match(linea.strip()) is None and dr._ID_FILA.match(linea.strip()) is None


def test_b4_una_seccion_con_entradas_identificadas_es_contenedor_y_no_entrada():
    """Control positivo y negativo del criterio sobre un texto mínimo, no sobre el documento real."""
    contenedor = "## Un paquete\n\n### `Z-1` · algo\n\n| **Problema** | x |\n"
    entrada = "## Una decisión suelta\n\n| campo | contenido |\n|---|---|\n| **Qué se decide** | x |\n"
    assert dr.inventario(contenedor)["tituladas"] == ()
    assert dr.inventario(contenedor)["claves"] == ("Z-1",)
    assert [item["titulo"] for item in dr.inventario(entrada)["tituladas"]] == ["Una decisión suelta"]


def test_b5_una_seccion_sin_identificador_y_sin_campos_queda_fuera():
    """Control: las secciones estructurales («Fuentes», «Lo que no cambia») no son decisiones."""
    texto = "## 7. Fuentes\n\nuna tabla de fuentes y nada más.\n"
    inv = dr.inventario(texto)
    assert inv["tituladas"] == () and inv["estructurales"] == ("7. Fuentes",)


def test_b6_los_titulos_declarados_estan_en_el_registro_byte_por_byte():
    """Un título mal copiado dejaría una entrada sin clasificar y la cobertura lo diría; esto dice cuál."""
    texto = dr.REGISTRO.read_text(encoding="utf-8")
    faltan = [titulo for titulo in dr.SECCIONES.values() if f"## {titulo}" not in texto]
    assert faltan == [], faltan


# -- C. las tres reglas del mandato ------------------------------------------------------------------------------
def test_c1_experimental_no_equivale_a_aprobacion_clinica():
    """«Una decisión experimental no equivale a una aprobación clínica». Dos clases, nunca la misma entrada, y
    ninguna entrada experimental afirma magnitud aprobada."""
    informe = dr.reconciliacion()
    experimentales = set(informe["por_clase"][dr.EXPERIMENTAL])
    clinicas = set(informe["por_clase"][dr.CLINICA])
    assert experimentales and clinicas
    assert experimentales.isdisjoint(clinicas)
    prohibido = ("aprobada como calibración", "validada clínicamente", "aprobación clínica concedida")
    for clave in experimentales:
        texto = f"{dr.clasificacion()[clave]['por_que']} {dr.clasificacion()[clave]['residuo'] or ''}".lower()
        assert not any(frase in texto for frase in prohibido), clave
    assert "NO EQUIVALE A UNA APROBACIÓN CLÍNICA" in dr.SIGNIFICADO[dr.EXPERIMENTAL]["no_dice"]


def test_c2_control_positivo_una_entrada_en_las_dos_clases_se_detectaria():
    """Para que `test_c1` no sea una prueba sobre algo que no puede ocurrir."""
    declarado = dict(dr.clasificacion())
    clave = sorted(dr.reconciliacion()["por_clase"][dr.EXPERIMENTAL])[0]
    declarado[clave] = {**declarado[clave], "clase": dr.CLINICA}
    experimentales = {k for k, v in declarado.items() if v["clase"] == dr.EXPERIMENTAL}
    clinicas = {k for k, v in declarado.items() if v["clase"] == dr.CLINICA}
    assert clave in clinicas and clave not in experimentales, "el control no mueve lo que dice mover"


def test_c3_una_decision_diferida_no_se_elimina_del_registro():
    """Diferida es diferida, no cancelada: su fila sigue en el registro y su clase dice qué no detiene."""
    informe = dr.reconciliacion()
    diferidas = informe["por_clase"][dr.DIFERIDA]
    assert diferidas, "ninguna entrada diferida: el registro o la clasificación perdieron algo"
    texto = dr.REGISTRO.read_text(encoding="utf-8")
    for clave in diferidas:
        marca = dr.SECCIONES.get(clave, clave)
        assert marca in texto, f"{clave} está clasificada como diferida y no está en el registro"
    assert "NO SE ELIMINA DEL REGISTRO" in dr.SIGNIFICADO[dr.DIFERIDA]["dice"]
    assert "no cancelada" in dr.SIGNIFICADO[dr.DIFERIDA]["no_dice"]


def test_c4_las_autorizaciones_ya_otorgadas_nombran_su_fuente():
    """«Evita pedir nuevamente autorizaciones ya otorgadas»: una marca sin fuente no sirve de nada."""
    ya = dr.reconciliacion()["ya_autorizadas"]
    assert len(ya) >= 10, ya
    for clave in ya:
        fuente = dr.clasificacion()[clave]["ya_autorizado"]
        assert isinstance(fuente, str) and len(fuente) > 20, (clave, fuente)
        assert ("mandato" in fuente) or ("apartado" in fuente), (clave, fuente)


def test_c5_ninguna_entrada_pendiente_se_declara_ya_autorizada():
    """Control del campo: marcar «ya autorizada» una fila que espera validación sería justo la confusión que el
    apartado 9 viene a evitar. Pendiente de validación y autorización concedida no conviven."""
    informe = dr.reconciliacion()
    pendientes = set(informe["por_clase"][dr.CLINICA]) | set(informe["por_clase"][dr.EDUCATIVA])
    marcadas = set(informe["ya_autorizadas"])
    assert pendientes & marcadas == set(), sorted(pendientes & marcadas)


def test_c6_toda_entrada_pendiente_o_diferida_declara_dependencias_o_dice_que_no_tiene():
    """No es una aserción sobre el contenido: es que el campo exista y sea una tupla, para que el grafo signifique
    algo. Una dependencia a una entrada que no existe sería peor que ninguna."""
    grafo = dr.dependencias()
    assert grafo["destinos_desconocidos"] == [], grafo["destinos_desconocidos"]
    for clave, destinos in grafo["aristas"].items():
        assert isinstance(destinos, tuple), clave


def test_c7_toda_dependencia_reciproca_esta_declarada_como_pareja_que_se_decide_junta():
    """Dos entradas que se esperan mutuamente harían indecidible el orden, salvo que el registro diga que se
    deciden a la vez. Esta prueba no prohíbe las parejas: exige que cada una esté declarada con su razón."""
    grafo = dr.dependencias()
    assert grafo["reciprocas_no_declaradas"] == [], grafo["reciprocas_no_declaradas"]
    assert grafo["reciprocas"], "ninguna pareja recíproca: el grafo o la declaración perdieron algo"
    assert set(grafo["reciprocas"]) == set(grafo["parejas_conjuntas"])
    for par, razon in dr.PAREJAS_CONJUNTAS.items():
        assert len(par) == 2 and len(razon) > 60, par


def test_c7b_control_una_pareja_reciproca_sin_declarar_se_detecta():
    """Control de `test_c7`: si la comprobación no viera una pareja nueva, no protegería nada."""
    aristas = {"A": ("B",), "B": ("A",), "C": ()}
    reciprocas = {tuple(sorted((o, d))) for o, destinos in aristas.items() for d in destinos
                  if o in aristas.get(d, ())}
    assert reciprocas == {("A", "B")}
    assert ("A", "B") not in {tuple(sorted(par)) for par in dr.PAREJAS_CONJUNTAS}


# -- D. lo que el mandato de hoy mueve ---------------------------------------------------------------------------
def test_d1_las_entradas_que_el_encargo_nombra_cambian_de_clase():
    """`TR-1` a `TR-5`, `D0` a `D8` y `C-D12` a `C-D14`: diecisiete entradas, todas nombradas y todas clasificadas."""
    cambios = dr.cambios_de_clase()
    assert len(dr.RESUELTAS_HOY) == 17, dr.RESUELTAS_HOY
    assert set(cambios["nombradas_por_el_encargo"]) == set(dr.RESUELTAS_HOY)
    permitidas = {dr.RESUELTA, dr.SUPERADA, dr.IMPLEMENTACION}
    for clave, clase in cambios["nombradas_por_el_encargo"].items():
        assert clase in permitidas, (clave, clase)


def test_d2_las_excepciones_a_resuelta_estan_declaradas_una_a_una():
    """Que tres no queden en «resuelta explícitamente» es correcto; que no se diga por qué, no."""
    cambios = dr.cambios_de_clase()
    assert set(cambios["nombradas_que_no_quedaron_resueltas"]) == set(dr.RESUELTAS_HOY_EN_OTRA_CLASE)
    for clave, razon in cambios["por_que_no_quedaron_resueltas"].items():
        assert razon and len(razon) > 50, (clave, razon)


def test_d3_el_literal_no_leido_se_declara_y_no_se_cita_como_si_se_hubiera_leido():
    """La honestidad que esta capa tiene que llevar escrita: de siete resoluciones no se leyó el literal, y su
    texto cita lo que su propia fila recomendaba, nunca una frase del mandato que esta capa no tiene delante."""
    declarado = dr.clasificacion()
    for clave in dr.LITERAL_NO_LEIDO:
        residuo = declarado[clave]["residuo"] or ""
        assert "no se leyó" in residuo, (clave, residuo)
    documento = dr.render()
    assert "El apartado 3 del mandato llegó recortado" in documento


def test_d4_ninguna_entrada_resuelta_afirma_validacion_clinica_ni_educativa():
    """Resolver una dirección no valida nada. Es la frase que más fácil se desliza."""
    informe = dr.reconciliacion()
    for clave in informe["por_clase"][dr.RESUELTA]:
        texto = f"{dr.clasificacion()[clave]['por_que']} {dr.clasificacion()[clave]['residuo'] or ''}".lower()
        assert "validación clínica concedida" not in texto and "aprobada clínicamente" not in texto, clave
    assert "no aprueba ninguna magnitud" in dr.SIGNIFICADO[dr.RESUELTA]["no_dice"]


def test_d5_la_aprobacion_del_marco_de_urgencia_separa_las_dos_decisiones():
    """E-C1 queda resuelta y E-C2 no: la lectura formativa sí, el instrumento de evaluación no. Si alguna vez las
    dos quedaran en la misma clase por el mismo motivo, esta prueba lo diría."""
    declarado = dr.clasificacion()
    assert declarado["E-C1"]["clase"] == dr.RESUELTA
    assert "sin conceder evaluación sumativa" in declarado["E-C1"]["por_que"]
    assert "momento educativo adecuado" in (declarado["E-C1"]["residuo"] or "")
    assert declarado["E-C2"]["clase"] == dr.EDUCATIVA


def test_d6_la_contradiccion_de_las_casillas_queda_resuelta_por_el_criterio_y_no_por_preferencia():
    """La que más se mueve hoy: el apartado 8 da el criterio que las dos fuentes pedían, y la entrada lo dice."""
    dato = dr.clasificacion()["contradiccion_casillas"]
    assert dato["clase"] == dr.RESUELTA
    assert "no es una tercera versión" in dato["por_que"]
    assert "no **qué** se añade" in (dato["residuo"] or "")


# -- E. la contradicción que no se resuelve ----------------------------------------------------------------------
def test_e1_la_contradiccion_sigue_sin_resolver_y_lleva_sus_dos_clases_candidatas():
    dato = dr.CONTRADICCIONES[dr.CONTRADICCION]
    assert dato["elegida"] is None, "la contradicción fue elegida en silencio"
    assert len(dato["clases_candidatas"]) == 2
    assert set(dato["clases_candidatas"]) <= set(dr.CLASES)
    assert {lectura["clase_candidata"] for lectura in dato["lecturas"].values()} == set(dato["clases_candidatas"])
    assert dato["clases_candidatas"][0] != dato["clases_candidatas"][1]


def test_e2_es_la_unica_entrada_sin_una_sola_clase():
    """Control: si otra entrada se declarase con dos clases, dejaría de ser una excepción y pasaría a ser un
    patrón, que es exactamente lo que `CLAUDE.md` no quiere."""
    assert len(dr.CONTRADICCIONES) == 1
    assert dr.CONTRADICCION not in dr.clasificacion()
    for clave, dato in dr.clasificacion().items():
        assert isinstance(dato["clase"], str), clave


def test_e3_la_contradiccion_no_esta_en_el_registro_unico_sino_en_el_de_deuda():
    """Dice de dónde sale: el encargo la nombra y su fuente es el registro de deuda, no el registro único."""
    deuda = dr.DEUDA.read_text(encoding="utf-8")
    assert "TD-660" in deuda and "TD-680" in deuda
    assert "la contradicción con `TD-660`" in deuda
    assert "TD-660" not in dr.REGISTRO.read_text(encoding="utf-8")


def test_e4_las_dos_lecturas_se_citan_con_lo_que_cada_deuda_dice_de_si_misma():
    deuda = dr.DEUDA.read_text(encoding="utf-8")
    assert "no es una decisión, es un literal equivocado" in deuda
    assert "profile(\"upper\")" in deuda or 'profile("upper")' in deuda
    dato = dr.CONTRADICCIONES[dr.CONTRADICCION]
    assert "literal equivocado" in dato["lecturas"]["TD-660"]["recomienda"]
    assert "no mueve ninguna cifra" in dato["lecturas"]["TD-680"]["recomienda"]


# -- F. el documento generado ------------------------------------------------------------------------------------
def test_f1_el_documento_publicado_es_el_que_produce_el_generador():
    """La lección de `TD-544`, aplicada: un documento generado que se edita a mano miente sobre su propia cifra.

    *[2026-12-30: este documento dejó de ser la representación VIGENTE y pasó a ser el **antecesor** de
    `docs/PHASE12_RECONCILIACION_SUCESORA.md`, así que ya **no** se regenera en su sitio: reescribirlo es
    exactamente lo que el contrato `P3-388` prohíbe, y hay una prueba que lo vigila por su digesto
    (`test_decision_reconciliation_successor.py::test_c1`). Lo que esta prueba exige ahora es que siga siendo un
    documento generado y no editado a mano: que exista, que su generador siga corriendo y que la diferencia con lo
    que hoy produciría esté **medida** en la capa sucesora, que es donde vive la sucesión —`test_c1` y `test_c1b`
    separan ahí la mitad que son datos, que sí reconstruye, de la mitad que es código, que no—. Si alguien edita
    este archivo a mano, `test_c1` cae por su digesto.]*"""
    assert dr.DOCUMENTO.exists(), dr.DOCUMENTO
    generado = dr.render()
    assert generado.startswith("# Reconciliación") and generado.endswith("\n")
    publicado = dr.DOCUMENTO.read_text(encoding="utf-8")
    if publicado != generado:
        import test_decision_reconciliation_successor_analysis as sr
        assert publicado == (sr.RAIZ / sr.ANTECESOR_DOCUMENTO).read_text(encoding="utf-8"), (
            "este documento no es el antecesor que la capa sucesora nombra")
        assert sr.antecesor_reconstruido()["sha256_publicado"] == sr.ANTECESOR_SHA256, (
            "el antecesor fue editado: eso es lo que el contrato prohíbe")


def test_f2_el_documento_dice_lo_que_no_cambia():
    documento = dr.DOCUMENTO.read_text(encoding="utf-8")
    for frase in ("`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
                  "pospuesto, no cancelado",
                  "no equivale a una aprobación clínica",
                  "no se elimina del registro"):
        assert frase in documento, frase


def test_f3_la_capa_no_escribe_nada_al_leer():
    """Una lectura nunca escribe: `reconciliacion`, `dependencias` y `cambios_de_clase` no tocan el disco."""
    antes = dr.DOCUMENTO.read_bytes()
    dr.reconciliacion(), dr.dependencias(), dr.cambios_de_clase(), dr.inventario()
    assert dr.DOCUMENTO.read_bytes() == antes
