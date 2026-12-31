"""Las pruebas de la comprobación de identificadores. Cada aserción con su control: un patrón que no ve lo que dice
ver no protege nada, y es exactamente el defecto que esta capa viene a cerrar."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_decision_file_ids_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("ids_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


I = _cargar()


# -- A. lo que hay hoy ----------------------------------------------------------------------------------------------
def test_a1_ningun_identificador_repetido_en_el_decision_file():
    d = I.informe()["decision_file"]
    assert d["repetidas"] == [], f"dos ciclos tomaron el mismo identificador SIN declararlo: {d['repetidas']}"
    # `TD-496`: la consolidación unió dos líneas paralelas y nueve identificadores quedaron tomados dos veces. No se
    # renumera ninguno --sería reescribir la historia de uno de los dos ciclos--: se RECONCILIAN por declaración, con
    # los títulos reales de las dos filas comprobados contra el documento. Lo que sigue siendo una falla: una colisión
    # sin declarar, y una declarada cuyos títulos no estén en el documento.
    colisiones = d["colisiones"]
    assert colisiones["declaradas_que_no_coinciden"] == [], colisiones["declaradas_que_no_coinciden"]
    de_mas = d["filas"] - d["distintas"]
    reconciliadas = sum(len(filas) - 1 for filas in colisiones["reconciliadas"].values())
    assert de_mas == reconciliadas, (de_mas, reconciliadas, sorted(colisiones["reconciliadas"]))
    assert sorted(colisiones["reconciliadas"]) == d["repetidas_todas"]


def test_a2_ningun_identificador_repetido_en_el_registro_de_deuda():
    """Se cuentan las DECLARACIONES. Una deuda que se continúa ciclos después lleva un segundo encabezado con su
    mismo número y la marca `· continuación`: es la misma deuda, no dos ciclos tomando el mismo número.

    *[2026-12-31, `TD-851`]* Con el censo reparado el registro trae **19** números declarados dos veces, y ninguno se
    renumera: los 19 están publicados y tienen consumidores. Se reconcilian por declaración, igual que las filas del
    Decision File y por el mismo motivo. Lo que sigue siendo una falla: una colisión sin declarar, y una declarada
    cuyos títulos no estén en el documento.
    """
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == [], f"dos ciclos tomaron el mismo número de deuda SIN declararlo: {d['repetidas']}"
    colisiones = d["colisiones"]
    assert colisiones["declaradas_que_no_coinciden"] == [], colisiones["declaradas_que_no_coinciden"]
    de_mas = d["declaraciones"] - d["distintas"]
    reconciliadas = sum(len(e) - 1 for e in colisiones["reconciliadas"].values())
    assert de_mas == reconciliadas == 19, (de_mas, reconciliadas)
    assert sorted(colisiones["reconciliadas"]) == sorted(colisiones["repetidas_todas"])
    assert d["entradas"] == d["declaraciones"] + d["continuaciones"]


def test_a4_ninguna_continuacion_sin_su_declaracion():
    """La marca no es una puerta trasera: continuar un número que nadie declaró es un problema, y se informa."""
    d = I.informe()["registro_de_deuda"]
    assert d["continuaciones_sin_declaracion"] == [], d["continuaciones_sin_declaracion"]


def test_a3_las_cifras_no_son_vacias():
    """Si el patrón dejara de encontrar filas, las dos de arriba pasarían sin medir nada."""
    informe = I.informe()
    assert informe["decision_file"]["filas"] > 700
    assert informe["registro_de_deuda"]["entradas"] > 100
    assert informe["decision_file"]["prefijos"] > 30


# -- B. el patrón ve LO QUE DICE VER --------------------------------------------------------------------------------
@pytest.mark.parametrize("fila", [
    "| FD-PRUEBA-01 | texto |",
    "| `FD-PRUEBA-01` | texto |",
    "| **FD-PRUEBA-01** | texto |",          # el adorno que la comprobación anterior NO veía
    "| **`FD-PRUEBA-01`** | texto |",
    "| `**FD-PRUEBA-01**` | texto |",
    "|  **FD-PRUEBA-01**  | texto |",
])
def test_b1_el_patron_encuentra_el_identificador_lleve_el_adorno_que_lleve(fila):
    """El 2026-12-22 la comprobación a mano era ciega a 127 filas en negrita de 819. El veredicto era correcto y la
    cifra que lo acompañaba, no: una comprobación tiene que ver todo el archivo para que su número signifique algo."""
    assert I.FILA.findall(fila) == ["FD-PRUEBA-01"], fila


def test_b2_control_la_negrita_esta_de_verdad_en_el_archivo():
    """Para que `test_b1` no sea una prueba sobre un caso que no existe: el archivo real lleva filas en negrita."""
    texto = I.COLA.read_text(encoding="utf-8")
    assert "| **FD-" in texto, "si ninguna fila llevara negrita, el caso de `test_b1` sería hipotético"
    en_negrita = [l for l in texto.splitlines() if l.startswith("| **FD-")]
    assert len(en_negrita) > 50, len(en_negrita)


def test_b3_el_patron_no_confunde_una_mencion_en_el_texto_con_una_fila():
    """Una fila es la PRIMERA columna. Citar `FD-ADAPT-01` en la prosa de otra fila no la duplica."""
    assert I.FILA.findall("| FD-OTRA-02 | continúa FD-ADAPT-01 y FD-ADAPT-02 |") == ["FD-OTRA-02"]
    assert I.FILA.findall("Texto suelto que nombra FD-ADAPT-01 sin ser una fila.") == []


# -- C. el control negativo: un duplicado de verdad se detecta --------------------------------------------------------
def test_c1_un_identificador_repetido_se_detecta(tmp_path, monkeypatch):
    falso = tmp_path / "cola.md"
    falso.write_text("| FD-X-01 | a |\n| **FD-X-01** | b |\n| FD-X-02 | c |\n", encoding="utf-8")
    monkeypatch.setattr(I, "COLA", falso)
    d = I.informe()["decision_file"]
    assert d["repetidas"] == ["FD-X-01"], d
    assert d["filas"] == 3 and d["distintas"] == 2


def test_c2_una_deuda_repetida_se_detecta(tmp_path, monkeypatch):
    """Una colisión de un número que **nadie reconcilió** es una falla, y sale por `repetidas`.

    *[2026-12-31, `TD-851`]* El número de este control es `TD-990`, que no está en la tabla de reconciliación: con
    `TD-900` el control medía otra cosa —ese número SÍ está declarado— y `test_c5` cubre esa otra ruta aparte.
    """
    falso = tmp_path / "deuda.md"
    falso.write_text("## TD-990 · una\n\n### TD-990 · otra\n\n## TD-991 · tercera\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == ["TD-990"], d
    assert d["niveles_de_encabezado"] == {"##": 2, "###": 1}


def test_c5_una_colision_declarada_cuyos_titulos_no_estan_en_el_documento_sigue_siendo_una_falla(tmp_path,
                                                                                                monkeypatch):
    """La segunda ruta, y es la que impide que la tabla de reconciliación sea una amnistía por número.

    Declarar `TD-900` no autoriza a que `TD-900` signifique cualquier cosa: los títulos se comparan contra el
    archivo. Un documento donde los dos encabezados de `TD-900` dicen otra cosa **no** pasa, y un TERCER encabezado
    del mismo número tampoco, porque el conteo también se compara.
    """
    falso = tmp_path / "deuda.md"
    falso.write_text("## TD-900 · una\n\n### TD-900 · otra\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == [], d
    assert [m["id"] for m in d["colisiones"]["declaradas_que_no_coinciden"]] == ["TD-900"], d["colisiones"]
    assert d["colisiones"]["reconciliadas"] == {}
    # Y el conteo: un tercer encabezado del mismo número, con los dos títulos buenos, tampoco pasa.
    dos = I.COLISIONES_DE_DEUDA_RECONCILIADAS["TD-900"]
    falso.write_text(f"## TD-900 — {dos[0]}\n\n## TD-900 — {dos[1]}\n\n## TD-900 — una tercera\n",
                     encoding="utf-8")
    tres = I.informe()["registro_de_deuda"]["colisiones"]
    assert [m["id"] for m in tres["declaradas_que_no_coinciden"]] == ["TD-900"], tres


def test_c3_la_marca_de_continuacion_no_tapa_una_colision_de_verdad(tmp_path, monkeypatch):
    """El control de la marca. Sin ella, dos encabezados del mismo número siguen siendo una colisión (`test_c2`);
    con ella, el segundo es la misma deuda; y una marca sobre un número que nadie declaró se informa aparte."""
    falso = tmp_path / "deuda.md"
    falso.write_text("## TD-900 · una\n\n### TD-900 · continuación — cerrada\n\n"
                     "### TD-902 · continuación — sin declaración\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == [], d
    assert d["declaraciones"] == 1 and d["continuaciones"] == 2
    assert d["continuadas"] == ["TD-900", "TD-902"]
    assert d["continuaciones_sin_declaracion"] == ["TD-902"], d


def test_c4_una_continuacion_mal_escrita_no_cuenta_como_marca(tmp_path, monkeypatch):
    """La marca es la palabra después del medio punto, no en cualquier sitio del título: «(ver la continuación al
    final)» en el encabezado de apertura no convierte esa apertura en una continuación."""
    falso = tmp_path / "deuda.md"
    falso.write_text("## TD-990 · una — ABIERTA (ver la continuación al final de este registro)\n\n"
                     "## TD-990 · otra\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == ["TD-990"], d
    assert d["continuaciones"] == 0


# -- D. lo que esta capa NO hace ---------------------------------------------------------------------------------------
def test_d1_los_dos_niveles_de_encabezado_se_informan_y_no_se_corrigen():
    """El registro usa `##` y `###`, y eso es forma, no identidad: se cuenta y se deja como está."""
    d = I.informe()["registro_de_deuda"]
    assert set(d["niveles_de_encabezado"]) <= {"##", "###"}
    # Los niveles se cuentan por ENCABEZADO; las entradas, por sujeto. Siete encabezados abren varias deudas, así que
    # los dos números no son el mismo y confundirlos volvería a tapar lo que `TD-851` destapó.
    # El piso, no la igualdad: el registro sólo crece, y la falla que `TD-851` destapó era ver **menos** (379 de
    # 619). Un piso muerde en esa dirección sin obligar a cada línea que escribe una deuda a tocar esta prueba.
    assert sum(d["niveles_de_encabezado"].values()) == d["encabezados"] >= 619
    assert d["entradas"] > d["encabezados"]
    assert "se INFORMA y no se corrige" in I.informe()["significa"]


def test_d2_solo_lee():
    """Ni escribe, ni importa `clinical_core`, ni llama a ninguna IA."""
    fuente = RUTA.read_text(encoding="utf-8")
    for prohibido in ("write_text", "open(", "clinical_core", "anthropic", "openai", "requests", "subprocess"):
        assert prohibido not in fuente, prohibido
    assert "read_text" in fuente


# -- E. el censo del registro de deuda VE LO QUE DICE VER (`TD-851`) --------------------------------------------------
@pytest.mark.parametrize("encabezado, esperado", [
    ("## TD-900 · un título", ("TD-900",)),
    ("## TD-900 — un título", ("TD-900",)),                 # la raya: 186 encabezados que el patrón NO veía
    ("### `TD-513` · un título", ("TD-513",)),              # el acento grave: 52 más
    ("### **TD-513** — un título", ("TD-513",)),
    ("## **`TD-513`** · un título", ("TD-513",)),
    ("## TD-909 · TD-910 — dos deudas en un encabezado", ("TD-909", "TD-910")),
    ("## TD-906 · TD-907 · TD-908 — tres", ("TD-906", "TD-907", "TD-908")),
])
def test_e1_el_lector_de_encabezados_los_ve_lleven_el_adorno_y_el_separador_que_lleven(encabezado, esperado):
    """El 2026-12-31 el patrón anterior era ciego a **240 de los 619** encabezados, porque exigía un medio punto justo
    detrás del número. Con esa venda el censo decía «ningún identificador repetido» mientras había **19** colisiones y
    daba 911 como mayor número declarado cuando el registro ya llegaba a 1206."""
    leidos = I.encabezados_de_la_deuda(encabezado)
    assert len(leidos) == 1, leidos
    assert leidos[0][1] == esperado, leidos


def test_e2_control_las_tres_formas_estan_de_verdad_en_el_archivo():
    """Para que `test_e1` no pruebe casos hipotéticos: el registro real trae las tres."""
    lineas = [l for l in I.DEUDA.read_text(encoding="utf-8").splitlines() if l.startswith("#")]
    con_raya = [l for l in lineas if re.match(r"^#{2,3} TD-\d+ —", l)]
    con_acento = [l for l in lineas if re.match(r"^#{2,3} `TD-\d+`", l)]
    con_cadena = [l for l in lineas if re.match(r"^#{2,3} TD-\d+ · TD-\d+", l)]
    assert len(con_raya) > 100, len(con_raya)
    assert len(con_acento) > 20, len(con_acento)
    assert len(con_cadena) >= 5, len(con_cadena)


def test_e3_una_mencion_en_el_titulo_de_otra_deuda_no_la_declara():
    """La cadena cuenta entera **sólo** si termina en raya. `### TD-427 · \u0060TD-367\u0060 no mordió...` cita a
    `TD-367`; no lo declara. Sin esa condición el censo inventaba tres colisiones que no existen."""
    assert I.encabezados_de_la_deuda("### TD-427 · `TD-367` no mordió, y eso depende de dónde")[0][1] == ("TD-427",)
    assert I.encabezados_de_la_deuda("### `TD-544` · `TD-367` se cumplió hoy")[0][1] == ("TD-544",)
    # Y el control en la otra dirección: con la raya detrás, los dos SÍ son sujetos.
    assert I.encabezados_de_la_deuda("### TD-427 · TD-367 — los dos")[0][1] == ("TD-427", "TD-367")


def test_e4_control_el_archivo_real_trae_las_dos_formas_de_la_cadena():
    texto = I.DEUDA.read_text(encoding="utf-8")
    assert re.search(r"^#{2,3} `TD-\d+` · `TD-\d+` [a-zA-Záéíóúñ]", texto, re.M), "la mención en prosa existe"
    assert re.search(r"^#{2,3} TD-\d+ · TD-\d+ —", texto, re.M), "la cadena de sujetos existe"


def test_e5_un_titulo_nunca_sale_vacio():
    """La lección de `TD-857` aplicada antes de que muerda: un título vacío haría que una colisión se pudiera
    declarar con `""`, y `declarado in real` da por buena la cadena vacía siempre."""
    assert all(titulo for _n, _s, _c, titulo in I.encabezados_de_la_deuda()), "algún encabezado dio título vacío"
    assert I.encabezados_de_la_deuda("## TD-900 — **`TD-613`: lo que sea**")[0][3], "ni el que empieza por código"


# -- F. la asignación central (`TD-851`) ------------------------------------------------------------------------------
def test_f1_la_asignacion_no_tiene_problemas_y_el_corte_es_real():
    """Lo que hay hoy: ninguna declaración por encima del corte fuera de su tramo, ningún tramo solapado."""
    a = I.informe()["registro_de_deuda"]["asignacion"]
    assert a["problemas"] == [], a["problemas"]
    assert a["corte"] == I.CORTE_DE_ASIGNACION == 1400
    reclamados = [linea for linea in a["reclamados"].values() if linea]
    assert reclamados, "al menos una línea tiene su tramo reclamado, o el mecanismo es decorativo"
    assert len(set(reclamados)) == len(reclamados), "dos tramos para la misma línea"


def test_f2_control_una_declaracion_fuera_de_todo_tramo_se_detecta(tmp_path, monkeypatch):
    """La dirección que importa: un número por encima del corte que no caiga en ningún tramo reservado."""
    falso = tmp_path / "deuda.md"
    falso.write_text("## TD-9999 — una línea que no reservó nada\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    problemas = I.problemas_de_asignacion()
    assert [p["que"] for p in problemas] == ["DECLARACION_FUERA_DE_TODO_TRAMO"], problemas
    assert problemas[0]["id"] == "TD-9999"


def test_f3_control_escribir_dentro_de_un_tramo_libre_se_detecta(tmp_path, monkeypatch):
    """Ésta es **la** colisión que el mecanismo previene: dos líneas que eligen el mismo tramo libre sin reclamarlo.
    Es lo que pasó con `TD-900` a `TD-917`, dos veces la misma noche."""
    libre = next(t for t, linea in I.RANGOS_RESERVADOS.items() if linea is None)
    falso = tmp_path / "deuda.md"
    falso.write_text(f"## TD-{libre[0]} — escrito sin reclamar el tramo\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    problemas = I.problemas_de_asignacion()
    assert [p["que"] for p in problemas] == ["DECLARACION_EN_UN_TRAMO_LIBRE"], problemas
    assert problemas[0]["tramo"] == libre


def test_f4_control_dos_tramos_solapados_se_detectan(monkeypatch):
    monkeypatch.setattr(I, "RANGOS_RESERVADOS", {(1400, 1499): "a", (1450, 1549): "b"})
    assert any(p["que"] == "TRAMOS_SOLAPADOS" for p in I.problemas_de_asignacion())
    monkeypatch.setattr(I, "RANGOS_RESERVADOS", {(1400, 1499): "a", (1500, 1599): ""})
    assert any(p["que"] == "TRAMO_RECLAMADO_SIN_LINEA" for p in I.problemas_de_asignacion())
    monkeypatch.setattr(I, "RANGOS_RESERVADOS", {(1499, 1400): "a"})
    assert any(p["que"] == "TRAMO_AL_REVES" for p in I.problemas_de_asignacion())


def test_f5_el_siguiente_tramo_se_deriva_del_documento_y_no_de_la_memoria_de_nadie(tmp_path, monkeypatch):
    """`siguiente_tramo_libre()` lee el mayor número que el registro ya declara. Si se lo pide con un registro que
    llega más arriba, devuelve otro tramo: no una constante escrita a mano.

    *[2026-12-31, `TD-1654`]* La afirmación es la misma; lo que se deriva ahora es el control. Antes el registro falso
    declaraba `TD-1650` y se exigía `movido["tramo"] == (1700, 1799)` y `real != movido`, lo que sólo era cierto
    mientras el registro REAL no declarara nada por encima del 1600: al abrirse `TD-1650` los dos lados caen en el
    mismo tramo siguiente y la prueba se ponía roja sin que nada se hubiera roto.

    *[2026-12-31, al integrar la re-ligación de perfusión: la aserción «por debajo» TAMBIÉN se movía, y la nota
    anterior afirmaba que no. Al reclamarse `(1600, 1649)` los tramos entre el 1405 del control y el real quedaron
    todos ocupados, así que los dos lados volvieron a caer en el mismo siguiente y `abajo != real` se puso roja sin
    que nada se hubiera roto — el mismo defecto que esa nota creía haber cerrado, una vuelta más abajo. La causa de
    fondo es que el control dependía de CUÁNTOS tramos estuvieran reclamados, que es estado del repositorio y cambia
    cada noche. Ahora la prueba declara ella misma el conjunto de tramos, de modo que mide la REGLA —el primer tramo
    libre por encima de lo declarado— y no el estado; sobre el registro real sólo se exige lo que es cierto sea cual
    sea ese conjunto.]*
    """
    real = I.siguiente_tramo_libre()
    assert real["mayor_declarado"] >= 1206, real
    assert real["tramo"] is not None and real["tramo"][0] > real["mayor_declarado"]
    falso = tmp_path / "deuda.md"
    monkeypatch.setattr(I, "DEUDA", falso)
    # La regla, con los tramos que declara LA PRUEBA: el resultado se mueve con el material y es siempre el primer
    # tramo libre por encima de lo declarado. Con el conjunto del repositorio esto no era medible, porque depende de
    # cuántos tramos estén reclamados ese día.
    monkeypatch.setattr(I, "RANGOS_RESERVADOS", {(1400, 1499): "a", (1500, 1599): None, (1600, 1699): None})
    falso.write_text("## TD-1405 — una línea que sólo declaró en el primer tramo\n", encoding="utf-8")
    abajo = I.siguiente_tramo_libre()
    assert abajo["mayor_declarado"] == 1405 and abajo["tramo"] == (1500, 1599), abajo
    falso.write_text("## TD-1505 — la misma pregunta, un tramo más arriba\n", encoding="utf-8")
    movido = I.siguiente_tramo_libre()
    assert movido["mayor_declarado"] == 1505 and movido["tramo"] == (1600, 1699), movido
    assert movido["tramo"] != abajo["tramo"], "si no se moviera, sería una constante disfrazada"
    # por encima del último tramo: lo DICE en vez de inventarlo, que es la rama que `si_no_queda_ninguno` documenta
    falso.write_text("## TD-1950 — una línea por encima del último tramo\n", encoding="utf-8")
    arriba = I.siguiente_tramo_libre()
    assert arriba["mayor_declarado"] == 1950 and arriba["tramo"] is None, arriba
    assert arriba["tramos_libres"] == (), arriba


def test_f6_las_19_colisiones_de_hoy_se_citan_sin_ambiguedad():
    """Lo que la reconciliación entrega a quien necesita citar una: `TD-900#1` y `TD-900#2`, por el ORDEN en que el
    documento las trae, que es el único orden que no depende de quién lo cuente."""
    reconciliadas = I.informe()["registro_de_deuda"]["colisiones"]["reconciliadas"]
    assert len(reconciliadas) == 19, sorted(reconciliadas)
    for ident, entradas in reconciliadas.items():
        assert [e["cita"] for e in entradas] == [f"{ident}#1", f"{ident}#2"], ident
        assert all(e["titulo"] for e in entradas), ident
    # Los tres que comparten su segunda declaración: UN encabezado con tres sujetos. No es un error de copia.
    compartido = {ident: reconciliadas[ident][1]["titulo"] for ident in ("TD-911", "TD-912", "TD-913")}
    assert len(set(compartido.values())) == 1, compartido


def test_f7_por_que_no_se_renumera_ninguna_de_las_19_esta_MEDIDO():
    """El mandato autoriza renombrar «las entradas nuevas **cuando sea seguro**». «Seguro» se mide: hoy las 19 tienen
    consumidores —de 2 a 19 módulos cada una—, cuatro se citan dentro de documentos generados con guarda byte a byte
    y dos dentro de registros sellados. Por eso la ruta es la reconciliación, y la medición lo dice en vez de que lo
    diga un informe."""
    r = I.consumidores_de_las_colisiones()
    assert set(r["por_identificador"]) == set(I.COLISIONES_DE_DEUDA_RECONCILIADAS)
    assert r["renumerables"] == (), r["renumerables"]
    assert r["verdicto"] == I.RENUMERAR_NINGUNA
    for ident, dato in r["por_identificador"].items():
        assert dato["modulos"], f"{ident} saldría sin consumidores: ¿el censo de módulos volvió a quedar en cero?"
    sellados = {i for i, d in r["por_identificador"].items() if d["sellados"]}
    generados = {i for i, d in r["por_identificador"].items() if d["generados"]}
    assert sellados == {"TD-843", "TD-862"}, sellados
    assert generados == {"TD-680", "TD-842", "TD-843", "TD-860"}, generados


def test_f8_control_un_numero_sin_consumidores_SI_sale_renumerable(monkeypatch):
    """La otra dirección, sin la cual `test_f7` no demuestra que la condición se evalúe: un número que no cita nadie
    sale `renumerable` y mueve el veredicto. Si el censo de módulos volviera a quedar en cero —ya pasó: filtrar
    `.claude` sobre la ruta ABSOLUTA vaciaba la lista dentro de un árbol de trabajo— las 19 saldrían renumerables y
    esta pareja de pruebas lo diría."""
    # El número se COMPONE: escrito como literal, este mismo archivo lo citaría y el control mediría otra cosa.
    # (Pasó: con el literal dentro, `modulos` traía este archivo y el número no salía renumerable.)
    inexistente = "TD-" + "9" * 6
    monkeypatch.setattr(I, "COLISIONES_DE_DEUDA_RECONCILIADAS", {inexistente: ("un título", "otro título")})
    r = I.consumidores_de_las_colisiones()
    assert r["renumerables"] == (inexistente,), r
    assert r["verdicto"] == I.RENUMERAR_ALGUNA


def test_e6_el_sufijo_de_letra_forma_parte_del_identificador():
    """`TD-480b` es una entrada propia. Leerla como `TD-480` inventaría una colisión con una deuda que no es la suya,
    y ordenarla rompería el conteo (`int("480b")`)."""
    leido = I.encabezados_de_la_deuda("### TD-480b · Las seis variantes de PostgreSQL")
    assert leido[0][1] == ("TD-480b",), leido
    assert I.numero_de("TD-480b") == 480 and I.numero_de("TD-480") == 480
    ids = {i for _n, sujetos, _c, _t in I.encabezados_de_la_deuda() for i in sujetos}
    assert "TD-480b" in ids and "TD-480" not in ids, "el registro real trae el sufijo y no la forma desnuda"
    assert I.informe()["registro_de_deuda"]["repetidas"] == [], "y no inventa una colisión con el 480"
