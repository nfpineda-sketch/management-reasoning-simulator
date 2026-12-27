"""El entorno de referencia para la verificación EXACTA, y cómo se comprueba que una máquina es ese entorno.

POR QUÉ EXISTE. Medido el 2026-12-22: los mismos cinco archivos del núcleo, el mismo commit, la misma vista previa,
las mismas versiones de dependencias, el mismo Python y el mismo pytest dan **335 pruebas y 0 fallas** en el
contenedor de desarrollo y **21 fallas** en GitHub Actions. Descartados por medición la concurrencia, el ejecutor y
las versiones de dependencias (la escalera está en `docs/revision/PHASE2_AMENDMENT_5_CONTROLLED_DIAGNOSIS.md` §4b).
Lo que queda es la máquina, y el núcleo común calcula con funciones trascendentes —`exp`, `expm1`, `log`, `log1p`,
`log2`, `log10`, `sqrt` y `tanh`, las ocho derivadas del propio árbol por AST y no de una lista escrita a mano: las
tres últimas las encontró la prueba que comprueba esa cobertura, no yo— cuyo ÚLTIMO BIT no está obligado a coincidir entre bibliotecas
matemáticas del sistema. Los registros congelados guardan 869 valores con doce o más decimales, así que un solo
último bit rompe una comparación de diccionarios sin mover nada clínico.

QUÉ ES ESTO Y QUÉ NO ES. Es una **huella de la plataforma para el cálculo**: unas cuantas evaluaciones de esas cinco
funciones en argumentos fijos, comparadas BIT A BIT por su representación hexadecimal, que es exacta y no depende de
cómo se imprima un flotante. No es una tolerancia, no compara fisiología, no toca ningún registro y no decide nada
clínico. Sirve para una sola cosa: poder decir si una máquina es o no es el entorno en el que los registros
congelados se generaron, y decirlo en UNA línea en vez de en veinticuatro diffs ilegibles.

LO QUE NO HACE, A PROPÓSITO. No afloja ninguna comparación: la igualdad exacta sigue siendo obligatoria para los
estados categóricos, las decisiones, los eventos, las transiciones y los resultados de invariantes. Y no declara
equivalencia clínica de nada: dos trayectorias que difieran en el último bit son numéricamente distintas, y si son
clínicamente equivalentes eso lo dice una persona docente, no la magnitud de la diferencia.
"""
from __future__ import annotations

import hashlib
import json
import math
import platform
import sys

#: Los argumentos: una rejilla determinista por función, en el orden de magnitud en que el núcleo las usa
#: (fracciones de 0 a 1 para las saturaciones y las cargas, minutos y mmHg para el resto). No son los argumentos
#: EXACTOS de la fisiología —esos dependen del caso— sino una muestra que cubre el rango; lo que se comprueba con
#: ella es la biblioteca, no la fisiología.
_FRACCIONES = (0.0, 0.05, 0.1, 0.25, 1.0 / 3.0, 0.5, 0.6666666666666666, 0.75, 0.9, 0.95, 1.0)
_MINUTOS = (1.0, 2.5, 7.0, 12.0, 20.0, 30.0, 45.0, 60.0, 90.0, 120.0)
_PRESIONES = (24.0, 40.0, 60.0, 65.0, 80.0, 97.0, 104.66666666666667, 120.0, 140.0)
#: `atanh` crece sin cota cuando su argumento se acerca a 1, que es justo donde el núcleo lo evalúa: la cuota de la
#: reserva cronotrópica gastada. Por eso lleva, además de la rejilla de fracciones, puntos pegados al 1.
_CERCA_DE_UNO = (0.99, 0.995, 0.999, 0.9995, 0.9999)

def _sin_repetir(pares):
    """Sin repetidos y en orden: dos pares iguales colapsan en la misma clave y entonces el número de pruebas
    declarado no sería el número de pruebas medido. Lo detectó `test_c3` en la primera versión de esta rejilla."""
    vistos, salida = set(), []
    for par in pares:
        if par not in vistos:
            vistos.add(par)
            salida.append(par)
    return tuple(salida)


PRUEBAS: tuple = _sin_repetir(
    [("exp", -x) for x in _FRACCIONES] + [("exp", -(m / 30.0)) for m in _MINUTOS]
    + [("expm1", -x) for x in _FRACCIONES] + [("expm1", -(m / 30.0)) for m in _MINUTOS]
    + [("log", 1.0 + x) for x in _FRACCIONES if x > 0] + [("log", p) for p in _PRESIONES]
    + [("log1p", x) for x in _FRACCIONES] + [("log1p", -x) for x in _FRACCIONES if x < 1.0]
    + [("log2", 1.0 + x) for x in _FRACCIONES if x > 0] + [("log2", p) for p in _PRESIONES]
    + [("log10", p) for p in _PRESIONES]
    + [("sqrt", x) for x in _FRACCIONES] + [("sqrt", p) for p in _PRESIONES]
    + [("tanh", x) for x in _FRACCIONES] + [("tanh", m / 30.0) for m in _MINUTOS]
    # `atanh`: lo llama `target_needed` (asthma_distress_migration) y la cota de `hr_shock`. El 1.0 va a propósito:
    # es un error de dominio y la huella lo registra como tal, no lo esconde.
    + [("atanh", x) for x in _FRACCIONES] + [("atanh", x) for x in _CERCA_DE_UNO]
)

#: Las funciones que el núcleo común usa de verdad. Si alguna vez usa otra, `test_numeric_reference.py` lo detecta:
#: una huella que no cubre una función no dice nada de ella.
FUNCIONES: tuple = ("atanh", "exp", "expm1", "log", "log1p", "log2", "log10", "sqrt", "tanh")


def valores() -> dict:
    """Cada prueba por su representación HEXADECIMAL, que es exacta: dos flotantes con el mismo hex son el mismo
    flotante, bit por bit, y la comparación no depende de cuántos decimales se impriman."""
    salida = {}
    for nombre, argumento in PRUEBAS:
        funcion = getattr(math, nombre)
        try:
            salida[f"{nombre}({argumento!r})"] = float(funcion(argumento)).hex()
        except ValueError as error:                      # dominio: se registra, no se oculta
            salida[f"{nombre}({argumento!r})"] = f"ValueError: {error}"
    return salida


def plataforma() -> dict:
    """Lo que identifica a la máquina para este fin. Nombres y versiones, nunca valores de variables de entorno."""
    libc, version_libc = platform.libc_ver()
    return {"python": platform.python_version(), "implementacion": platform.python_implementation(),
            "maquina": platform.machine(), "sistema": platform.system(),
            "libc": libc or "desconocida", "libc_version": version_libc or "desconocida",
            "float_repr_style": sys.float_repr_style,
            "float_info": {k: getattr(sys.float_info, k) for k in ("mant_dig", "epsilon", "radix", "rounds")}}


def huella() -> dict:
    """La huella completa: la plataforma, los valores y su digesto. El digesto es lo que se compara de un vistazo."""
    medidos = valores()
    return {"plataforma": plataforma(), "valores": medidos,
            "digesto": hashlib.sha256(json.dumps(medidos, sort_keys=True).encode()).hexdigest(),
            "cuantas_pruebas": len(medidos)}


#: El entorno de referencia: el digesto de la máquina en la que los registros congelados de `clinical_core/` se
#: generaron y en la que se reproducen. Se fija aquí, medido, y NO se actualiza para hacer pasar otra máquina: si
#: otra máquina da otro digesto, lo que dice la huella es que esa máquina no es el entorno de referencia, no que la
#: referencia esté mal.
#: Sucesión de la huella numérica. La primera representación cubría OCHO funciones y 144 evaluaciones, y
#: queda nombrada aquí: no se reescribe, se sucede. La vigente añade `atanh`, que el núcleo llama en
#: `target_needed` y en la cota de `hr_shock`, y que la primera NO cubría (`TD-273`). Las 144 evaluaciones
#: anteriores dan el MISMO valor en la vigente, comprobado hoja por hoja: la sucesión amplía, no corrige.
REFERENCIA_DIGESTO_ANTERIOR = "475d87ebdc87d5ba9887fd111ac3316dfae4553b2f9ed57ef2c2a290838dac65"      # 8 funciones, 144 evaluaciones, 2026-12-22
REFERENCIA_DIGESTO = "aaab6cdfdcf860041dc451cf620d0b887f009eee67d9b956536e2c99f2e294c8"      # 9 funciones, 160 evaluaciones, 2026-12-22
REFERENCIA_PLATAFORMA = {"python": "3.11.18", "implementacion": "CPython", "maquina": "x86_64", "sistema": "Linux",
                         "libc": "glibc", "libc_version": "2.39"}


def es_la_referencia() -> dict:
    """¿Es esta máquina el entorno de referencia para la verificación exacta? Con el porqué, no sólo el sí o el no."""
    actual = huella()
    iguales = actual["digesto"] == REFERENCIA_DIGESTO
    difieren = []
    if not iguales:
        esperados = REFERENCIA_VALORES
        for clave, valor in actual["valores"].items():
            if esperados.get(clave) != valor:
                difieren.append({"prueba": clave, "referencia": esperados.get(clave), "aqui": valor})
    plataforma_distinta = {k: {"referencia": v, "aqui": actual["plataforma"].get(k)}
                           for k, v in REFERENCIA_PLATAFORMA.items() if actual["plataforma"].get(k) != v}
    # `TD-495`: el digesto numérico NO es toda la referencia. El 2026-12-27 este contenedor dio
    # `es_la_referencia: true` con **CPython 3.13.18** en vez de 3.11.18 --misma glibc, mismos números-- y, con ese
    # «sí», siete reproducciones exactas de texto fuente fallaron aquí y pasaron en la referencia. El intérprete no
    # cambia `atanh`, pero sí cambia lo que un intérprete produce al leer y serializar su propio código, que es de lo
    # que viven esas reproducciones. La compuerta leía `plataforma_que_difiere` y no la miraba: ahora la mira, y lo
    # que la plataforma declara distinto **cuenta**. Es la misma clase de hueco que `TD-490`: un portón que decía que
    # sí sin comprobar la máquina.
    es = iguales and not plataforma_distinta
    return {"es_la_referencia": es, "el_digesto_numerico_coincide": iguales, "digesto_aqui": actual["digesto"],
            "digesto_de_referencia": REFERENCIA_DIGESTO,
            "pruebas_que_difieren": difieren[:20], "cuantas_difieren": len(difieren),
            "plataforma_que_difiere": plataforma_distinta,
            "significa": ("una máquina que no es la referencia puede dar un último bit distinto en una función "
                          "trascendente, y entonces los registros congelados no se reproducen en ella. Eso NO es un "
                          "defecto de la fisiología ni autoriza ninguna tolerancia: es que la verificación exacta "
                          "pertenece al entorno de referencia")}


#: Los valores de referencia, medidos en esa máquina y fijados aquí: lo que permite decir QUÉ prueba
#: difiere, y no sólo que el digesto no cuadra.
REFERENCIA_VALORES: dict = {
    "atanh(0.0)": "0x0.0p+0",
    "atanh(0.05)": "0x1.99f11cd5f7091p-5",
    "atanh(0.1)": "0x1.9af93cd234412p-4",
    "atanh(0.25)": "0x1.058aefa811452p-2",
    "atanh(0.3333333333333333)": "0x1.62e42fefa39efp-2",
    "atanh(0.5)": "0x1.193ea7aad030ap-1",
    "atanh(0.6666666666666666)": "0x1.9c041f7ed8d33p-1",
    "atanh(0.75)": "0x1.f2272ae325a57p-1",
    "atanh(0.9)": "0x1.78e360604b32dp+0",
    "atanh(0.95)": "0x1.d4ef968880dd4p+0",
    "atanh(0.99)": "0x1.52c581997cd85p+1",
    "atanh(0.995)": "0x1.7f4b24d3a30eep+1",
    "atanh(0.999)": "0x1.e66cfde9c7c2dp+1",
    "atanh(0.9995)": "0x1.0966ce6ff267ap+2",
    "atanh(0.9999)": "0x1.3ce8f5de1814cp+2",
    "atanh(1.0)": "ValueError: math domain error",
    "exp(-0.0)": "0x1.0000000000000p+0",
    "exp(-0.03333333333333333)": "0x1.ef36f2df78404p-1",
    "exp(-0.05)": "0x1.e7078b0a726a6p-1",
    "exp(-0.08333333333333333)": "0x1.d7100fbf669bdp-1",
    "exp(-0.1)": "0x1.cf46d99d52b3ap-1",
    "exp(-0.23333333333333334)": "0x1.95728c9aeb923p-1",
    "exp(-0.25)": "0x1.8ebef9eac820bp-1",
    "exp(-0.3333333333333333)": "0x1.6edd3122f2ea5p-1",
    "exp(-0.4)": "0x1.57343067270eep-1",
    "exp(-0.5)": "0x1.368b2fc6f960ap-1",
    "exp(-0.6666666666666666)": "0x1.06de9bcee72dep-1",
    "exp(-0.75)": "0x1.e3b40ebefcd7ep-2",
    "exp(-0.9)": "0x1.a053cc0086e1ep-2",
    "exp(-0.95)": "0x1.8c05d6bf08dc0p-2",
    "exp(-1.0)": "0x1.78b56362cef38p-2",
    "exp(-1.5)": "0x1.c8f87724b5c1dp-3",
    "exp(-2.0)": "0x1.152aaa3bf81ccp-3",
    "exp(-3.0)": "0x1.97db0ccceb0afp-5",
    "exp(-4.0)": "0x1.2c155b8213cf4p-6",
    "expm1(-0.0)": "-0x0.0p+0",
    "expm1(-0.03333333333333333)": "-0x1.0c90d2087bfc0p-5",
    "expm1(-0.05)": "-0x1.8f874f58d95a1p-5",
    "expm1(-0.08333333333333333)": "-0x1.477f8204cb21bp-4",
    "expm1(-0.1)": "-0x1.85c933156a62cp-4",
    "expm1(-0.23333333333333334)": "-0x1.aa35cd9451b74p-3",
    "expm1(-0.25)": "-0x1.c5041854df7d4p-3",
    "expm1(-0.3333333333333333)": "-0x1.22459dba1a2b6p-2",
    "expm1(-0.4)": "-0x1.51979f31b1e25p-2",
    "expm1(-0.5)": "-0x1.92e9a0720d3ecp-2",
    "expm1(-0.6666666666666666)": "-0x1.f242c86231a44p-2",
    "expm1(-0.75)": "-0x1.0e25f8a081941p-1",
    "expm1(-0.9)": "-0x1.2fd619ffbc8f1p-1",
    "expm1(-0.95)": "-0x1.39fd14a07b920p-1",
    "expm1(-1.0)": "-0x1.43a54e4e98864p-1",
    "expm1(-1.5)": "-0x1.8dc1e236d28f9p-1",
    "expm1(-2.0)": "-0x1.bab5557101f8dp-1",
    "expm1(-3.0)": "-0x1.e6824f33314f5p-1",
    "expm1(-4.0)": "-0x1.f69f5523ef618p-1",
    "log(1.05)": "0x1.8fb063ef2c7f0p-5",
    "log(1.1)": "0x1.8663f793c46ccp-4",
    "log(1.25)": "0x1.c8ff7c79a9a22p-3",
    "log(1.3333333333333333)": "0x1.269621134db91p-2",
    "log(1.5)": "0x1.9f323ecbf984cp-2",
    "log(1.6666666666666665)": "0x1.058aefa811451p-1",
    "log(1.75)": "0x1.1e85f5e7040d0p-1",
    "log(1.9)": "0x1.48a11293d785bp-1",
    "log(1.95)": "0x1.55edbb450a914p-1",
    "log(104.66666666666667)": "0x1.29a66414e0ed8p+2",
    "log(120.0)": "0x1.326643c4479c9p+2",
    "log(140.0)": "0x1.3c43de946885ep+2",
    "log(2.0)": "0x1.62e42fefa39efp-1",
    "log(24.0)": "0x1.96ca77c922cf9p+1",
    "log(40.0)": "0x1.d82d33b32720dp+1",
    "log(60.0)": "0x1.0609bdc65328bp+2",
    "log(65.0)": "0x1.0b29293942975p+2",
    "log(80.0)": "0x1.18731fd788044p+2",
    "log(97.0)": "0x1.24c8108e54bf8p+2",
    "log10(104.66666666666667)": "0x1.028914d8d1e56p+1",
    "log10(120.0)": "0x1.0a229c6f1d93fp+1",
    "log10(140.0)": "0x1.12b452cf22250p+1",
    "log10(24.0)": "0x1.61558620b90fep+0",
    "log10(40.0)": "0x1.9a209a84fbd00p+0",
    "log10(60.0)": "0x1.c734eb9bbd3ffp+0",
    "log10(65.0)": "0x1.d01b16f9433cfp+0",
    "log10(80.0)": "0x1.e730e7c779b7fp+0",
    "log10(97.0)": "0x1.fc9d12874a6cep+0",
    "log1p(-0.05)": "-0x1.a431d5bcc1938p-5",
    "log1p(-0.1)": "-0x1.af8e8210a415ep-4",
    "log1p(-0.25)": "-0x1.269621134db92p-2",
    "log1p(-0.3333333333333333)": "-0x1.9f323ecbf984cp-2",
    "log1p(-0.5)": "-0x1.62e42fefa39efp-1",
    "log1p(-0.6666666666666666)": "-0x1.193ea7aad030ap+0",
    "log1p(-0.75)": "-0x1.62e42fefa39efp+0",
    "log1p(-0.9)": "-0x1.26bb1bbb55516p+1",
    "log1p(-0.95)": "-0x1.7f7427b73e38fp+1",
    "log1p(0.0)": "0x0.0p+0",
    "log1p(0.05)": "0x1.8fb063ef2c7eap-5",
    "log1p(0.1)": "0x1.8663f793c46c7p-4",
    "log1p(0.25)": "0x1.c8ff7c79a9a22p-3",
    "log1p(0.3333333333333333)": "0x1.269621134db92p-2",
    "log1p(0.5)": "0x1.9f323ecbf984cp-2",
    "log1p(0.6666666666666666)": "0x1.058aefa811452p-1",
    "log1p(0.75)": "0x1.1e85f5e7040d0p-1",
    "log1p(0.9)": "0x1.48a11293d785cp-1",
    "log1p(0.95)": "0x1.55edbb450a914p-1",
    "log1p(1.0)": "0x1.62e42fefa39efp-1",
    "log2(1.05)": "0x1.20508f547edfbp-4",
    "log2(1.1)": "0x1.199b728cb9d0cp-3",
    "log2(1.25)": "0x1.49a784bcd1b8bp-2",
    "log2(1.3333333333333333)": "0x1.a8ff971810a5dp-2",
    "log2(1.5)": "0x1.2b803473f7ad1p-1",
    "log2(1.6666666666666665)": "0x1.79538dea712f3p-1",
    "log2(1.75)": "0x1.9d5d9fd5010b3p-1",
    "log2(1.9)": "0x1.da1c9885a0c3cp-1",
    "log2(1.95)": "0x1.ed4c7afa075d7p-1",
    "log2(104.66666666666667)": "0x1.ad6b0a6dcea51p+2",
    "log2(120.0)": "0x1.ba0a7eda4c113p+2",
    "log2(140.0)": "0x1.c8462c466d3cfp+2",
    "log2(2.0)": "0x1.0000000000000p+0",
    "log2(24.0)": "0x1.2570068e7ef5ap+2",
    "log2(40.0)": "0x1.549a784bcd1b9p+2",
    "log2(60.0)": "0x1.7a0a7eda4c113p+2",
    "log2(65.0)": "0x1.816e79685c2d2p+2",
    "log2(80.0)": "0x1.949a784bcd1b9p+2",
    "log2(97.0)": "0x1.a664f8d569395p+2",
    "sqrt(0.0)": "0x0.0p+0",
    "sqrt(0.05)": "0x1.c9f25c5bfedd9p-3",
    "sqrt(0.1)": "0x1.43d136248490fp-2",
    "sqrt(0.25)": "0x1.0000000000000p-1",
    "sqrt(0.3333333333333333)": "0x1.279a74590331cp-1",
    "sqrt(0.5)": "0x1.6a09e667f3bcdp-1",
    "sqrt(0.6666666666666666)": "0x1.a20bd700c2c3ep-1",
    "sqrt(0.75)": "0x1.bb67ae8584caap-1",
    "sqrt(0.9)": "0x1.e5b9d136c6d96p-1",
    "sqrt(0.95)": "0x1.f3092ece5bc35p-1",
    "sqrt(1.0)": "0x1.0000000000000p+0",
    "sqrt(104.66666666666667)": "0x1.4761abff8f0c1p+3",
    "sqrt(120.0)": "0x1.5e8add236a58fp+3",
    "sqrt(140.0)": "0x1.7aa10d193c22dp+3",
    "sqrt(24.0)": "0x1.3988e1409212ep+2",
    "sqrt(40.0)": "0x1.94c583ada5b53p+2",
    "sqrt(60.0)": "0x1.efbdeb14f4edap+2",
    "sqrt(65.0)": "0x1.01fe03f61bad0p+3",
    "sqrt(80.0)": "0x1.1e3779b97f4a8p+3",
    "sqrt(97.0)": "0x1.3b29d7d635662p+3",
    "tanh(0.0)": "0x0.0p+0",
    "tanh(0.03333333333333333)": "0x1.10f72ff9a5c30p-5",
    "tanh(0.05)": "0x1.99424e535f6f9p-5",
    "tanh(0.08333333333333333)": "0x1.548b9f3ca46edp-4",
    "tanh(0.1)": "0x1.983d7795f413ap-4",
    "tanh(0.23333333333333334)": "0x1.d5610a65c53cep-3",
    "tanh(0.25)": "0x1.f597ea69a1c86p-3",
    "tanh(0.3333333333333333)": "0x1.493aa293c8802p-2",
    "tanh(0.4)": "0x1.8511573c242d6p-2",
    "tanh(0.5)": "0x1.d9353d7568af3p-2",
    "tanh(0.6666666666666666)": "0x1.2a6286b5df251p-1",
    "tanh(0.75)": "0x1.45323e552f228p-1",
    "tanh(0.9)": "0x1.6ebe982d6605dp-1",
    "tanh(0.95)": "0x1.7ac4d816b6c0cp-1",
    "tanh(1.0)": "0x1.85efab514f394p-1",
    "tanh(1.5)": "0x1.cf6f9786df577p-1",
    "tanh(2.0)": "0x1.ed9505e1bc3d4p-1",
    "tanh(3.0)": "0x1.fd77d111a0b00p-1",
    "tanh(4.0)": "0x1.ffa81708a0b42p-1",
}
