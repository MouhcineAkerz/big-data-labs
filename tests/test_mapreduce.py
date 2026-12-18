"""Rejoue chaque job MapReduce en local (map | sort | reduce) et compare
la sortie aux résultats obtenus sur le cluster Hadoop."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "hadoop"
DATA = (ROOT / "data" / "purchases.txt").read_text(encoding="utf-8")


def run(script, text):
    return subprocess.run(
        [sys.executable, str(ROOT / "mapreduce" / script)],
        input=text, capture_output=True, text=True, check=True,
    ).stdout


def job(mapper, reducer, lines=None):
    text = DATA if lines is None else "".join(DATA.splitlines(keepends=True)[:lines])
    mapped = run(mapper, text)
    shuffled = "".join(sorted(mapped.splitlines(keepends=True)))
    return run(reducer, shuffled)


def expected(name):
    return (ROOT / "resultats" / name).read_text(encoding="utf-8").strip()


def test_mapper_extrait():
    sortie = run("mapper.py", DATA).splitlines()[:10]
    assert "\n".join(sortie) == expected("2_mapper_extrait.txt")


@pytest.mark.parametrize("mapper,reducer,lines,fichier", [
    ("mapper.py", "reducer.py", 20, "3_reducer_20_premieres_lignes.txt"),
    ("mapper.py", "reducer.py", None, "4_ventes_par_magasin.txt"),
    ("mapper_category.py", "reducer.py", None, "5_ventes_par_categorie.txt"),
    ("mapper.py", "reducer_max.py", None, "6_vente_max_par_magasin.txt"),
])
def test_jobs(mapper, reducer, lines, fichier):
    assert job(mapper, reducer, lines).strip() == expected(fichier)
