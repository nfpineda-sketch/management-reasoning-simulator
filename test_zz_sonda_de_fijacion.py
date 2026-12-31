"""Sonda temporal de medicion: `fijacion_de_un_arnes_nuevo()` la crea y la borra."""
import pathlib


def test_sonda():
    fuente = (pathlib.Path(__file__).resolve().parent / 'regression_v0713_longitudinal_intent_treatment_state.py').read_text(encoding='utf-8')
    assert 'MVP v0.8.21 — dynamic learner-visible ECG with lower-pressure PS001 entry' in fuente
