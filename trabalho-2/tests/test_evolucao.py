import json
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest


PASTA_PROJETO = Path(__file__).resolve().parents[1]
SVG = {"svg": "http://www.w3.org/2000/svg"}


@pytest.mark.parametrize(
    ("argumentos", "total_rodadas"),
    [
        (["--rodadas", "3"], 3),
        (["--sensibilidade"], 12),
    ],
)
def test_cli_grava_evolucao_da_execucao_base(tmp_path, argumentos, total_rodadas):
    subprocess.run(
        [sys.executable, "-m", "simulador", "--saida", str(tmp_path), *argumentos],
        cwd=PASTA_PROJETO,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    caminho = tmp_path / "evolucao.svg"
    assert caminho.is_file(), f"A CLI não criou {caminho}"
    grafico = ET.parse(caminho).getroot()

    registros = [
        json.loads(linha)
        for linha in (tmp_path / "rodadas.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    rodadas = list(range(1, total_rodadas + 1))
    assert [registro["rodada"] for registro in registros] == rodadas

    for chave in ("ingressos_scalper", "legitimos_sem_ingresso", "falsos_positivos"):
        serie = grafico.find(f".//svg:g[@id='{chave}']", SVG)
        assert serie is not None, chave
        marcadores = serie.findall("svg:circle", SVG)
        assert [int(ponto.attrib["data-rodada"]) for ponto in marcadores] == rodadas
        assert [int(ponto.attrib["data-valor"]) for ponto in marcadores] == [
            registro["resultado"][chave] for registro in registros
        ]
        linha = serie.find("svg:polyline", SVG)
        assert linha is not None
        assert linha.attrib["points"].split() == [
            f'{ponto.attrib["cx"]},{ponto.attrib["cy"]}' for ponto in marcadores
        ]

    # A maior contagem deve ficar mais alta no gráfico SVG (coordenada y menor).
    pontos_scalper = grafico.findall(".//svg:g[@id='ingressos_scalper']/svg:circle", SVG)
    assert float(pontos_scalper[1].attrib["cy"]) < float(pontos_scalper[0].attrib["cy"])
    assert float(pontos_scalper[0].attrib["cy"]) < float(pontos_scalper[2].attrib["cy"])
