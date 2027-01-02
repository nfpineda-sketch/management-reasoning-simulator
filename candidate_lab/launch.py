"""El punto de entrada **de desarrollo** con el que se abre el laboratorio del candidato sin montar cuentas.

PARA QUÉ EXISTE. `app.py` llega al laboratorio sólo con el modo de cuentas encendido y una cuenta **docente**, que es
lo correcto para la aplicación y un estorbo para quien sólo quiere abrir el entorno experimental y jugar con él. Este
guion dibuja **exactamente la misma página** —`candidate_lab.ui.page`, con la misma decisión de la compuerta— y nada
más. No es una ruta nueva de la aplicación: `app.py` no lo importa, ninguna pantalla lo alcanza y no cambia una coma
de lo que ve un residente.

CÓMO SE ABRE, desde la raíz del repositorio::

    MRS_CANDIDATE_LAB=on \\
    MRS_PHASE3_SHADOW=shadow_compare \\
    MRS_OFFLINE_CASES=1 \\
    MRS_CANDIDATE_LAB_STORE="$(mktemp -d)" \\
    python3.11 -m streamlit run candidate_lab/launch.py

La compuerta sigue **fallando cerrado** ante sus trece condiciones: si falta una de las cuatro variables, o si en este
proceso hay nombrada una bandera de autoridad, una vista previa de certificación, otro entorno o el piloto, la página
dice que el laboratorio no está disponible y **enumera el problema** en vez de abrirse a medias. El almacén tiene que
ser un directorio que exista: de ahí el `mktemp -d`.

LO QUE ESTO **NO** CONCEDE. Ni autoridad en tiempo de ejecución —`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`—,
ni validación clínica, ni aprobación para residentes, ni revisión docente de ninguna trayectoria. El núcleo que corre
es `PHASE2_AMENDMENT_7`, cuyo propio registro dice `CANDIDATE`, y la cabecera de la página lo enseña.
"""
from __future__ import annotations

#: El rol con el que se evalúa la compuerta en este guion. La aplicación lo toma de la cuenta de quien entró; aquí no
#: hay portal de cuentas que lo diga, así que se nombra, y la compuerta sigue comprobando sus otras doce condiciones.
DEVELOPMENT_ROLE = "faculty"


def main() -> None:
    """Dibuja la página del laboratorio. La compuerta decide; este guion no decide nada."""
    import streamlit as st

    import candidate_lab
    import candidate_lab.ui as ui

    decision = candidate_lab.decide(accounts=True, role=DEVELOPMENT_ROLE,
                                    on_cloud=candidate_lab._on_cloud(),
                                    in_secrets=candidate_lab._in_secrets(st, candidate_lab.FLAG))
    if not decision.get("enabled"):
        st.title("Candidate physiology lab")
        st.error("CANDIDATE PHYSIOLOGY LAB UNAVAILABLE")
        st.write("No candidate encounter can run in this process: the configuration is incomplete or not allowed.")
        for problem in decision.get("problems", ()):
            st.write("• " + str(problem))
        return
    ui.page(st, decision)


main()
