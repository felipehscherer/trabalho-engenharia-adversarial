"""Geração do gráfico SVG a partir das métricas calculadas por rodada."""
from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


SERIES = (
    ("ingressos_scalper", "Ingressos do scalper", "#1d4ed8", "", 3, 66),
    ("legitimos_sem_ingresso", "Legítimos sem ingresso", "#b45309", "8 5", 5, 300),
    ("falsos_positivos", "Falsos positivos", "#047857", "2 5", 7, 570),
)


def gravar_evolucao(registros: list[dict[str, Any]], destino: Path) -> None:
    """Grava um ponto por rodada e por série, na ordem da execução."""
    esquerda, direita = 66, 864
    topo, base = 88, 320
    maior_valor = max(
        (registro["resultado"][chave] for registro in registros for chave, *_ in SERIES),
        default=0,
    )
    passo_y = max(1, (maior_valor + 4) // 5)
    limite_y = max(passo_y, ((maior_valor + passo_y - 1) // passo_y) * passo_y)
    quantidade = len(registros)
    espacamento = (direita - esquerda) / max(quantidade - 1, 1)
    posicoes_x = [
        esquerda + indice * espacamento if quantidade > 1 else (esquerda + direita) / 2
        for indice in range(quantidade)
    ]

    svg = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "viewBox": "0 0 900 430",
        "width": "900",
        "height": "430",
        "role": "img",
        "aria-labelledby": "titulo descricao",
        "font-family": "system-ui, sans-serif",
        "font-size": "14",
        "fill": "#172033",
    })
    ET.SubElement(svg, "title", id="titulo").text = "Evolução da venda por rodada"
    ET.SubElement(svg, "desc", id="descricao").text = (
        "Contagens por rodada de ingressos do scalper, compradores legítimos sem "
        "ingresso e falsos positivos."
    )
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="#ffffff")
    ET.SubElement(svg, "text", {
        "x": str(esquerda), "y": "37", "font-size": "26", "font-weight": "700",
    }).text = "Evolução da venda por rodada"
    ET.SubElement(svg, "text", x=str(esquerda), y="70").text = "Contagem"

    def altura(valor: int) -> float:
        return base - (base - topo) * valor / limite_y

    for valor in range(0, limite_y + 1, passo_y):
        y = altura(valor)
        ET.SubElement(svg, "line", {
            "x1": str(esquerda), "x2": str(direita), "y1": f"{y:.2f}", "y2": f"{y:.2f}",
            "stroke": "#64748b" if valor == 0 else "#cbd5e1",
        })
        ET.SubElement(svg, "text", {
            "x": str(esquerda - 12), "y": f"{y + 5:.2f}", "text-anchor": "end",
        }).text = str(valor)

    # Limita a densidade dos rótulos do eixo, preservando todos os pontos.
    passo_rotulos = max(1, (quantidade - 1 + 11) // 12)
    for indice in range(0, quantidade, passo_rotulos):
        ET.SubElement(svg, "text", {
            "x": f"{posicoes_x[indice]:.2f}", "y": "350", "text-anchor": "middle",
        }).text = str(registros[indice]["rodada"])
    ET.SubElement(svg, "text", {
        "x": str((esquerda + direita) / 2), "y": "375", "text-anchor": "middle",
    }).text = "Rodada"

    for chave, rotulo, cor, tracejado, raio, legenda_x in SERIES:
        serie = ET.SubElement(svg, "g", id=chave, stroke=cor, fill="none")
        valores = [registro["resultado"][chave] for registro in registros]
        coordenadas = list(zip(posicoes_x, map(altura, valores)))
        atributos_linha = {"stroke-width": "2.5"}
        if tracejado:
            atributos_linha["stroke-dasharray"] = tracejado
        ET.SubElement(serie, "polyline", {
            "points": " ".join(f"{x:.2f},{y:.2f}" for x, y in coordenadas),
            **atributos_linha,
        })
        for registro, valor, (x, y) in zip(registros, valores, coordenadas):
            rodada = registro["rodada"]
            marcador = ET.SubElement(serie, "circle", {
                "cx": f"{x:.2f}", "cy": f"{y:.2f}", "r": str(raio),
                "stroke-width": "1.8", "data-rodada": str(rodada),
                "data-valor": str(valor),
            })
            ET.SubElement(marcador, "title").text = f"Rodada {rodada} · {rotulo}: {valor}"
        ET.SubElement(svg, "line", {
            "x1": str(legenda_x), "x2": str(legenda_x + 28), "y1": "400", "y2": "400",
            "stroke": cor, **atributos_linha,
        })
        ET.SubElement(svg, "text", x=str(legenda_x + 36), y="405").text = rotulo

    ET.indent(svg)
    ET.ElementTree(svg).write(destino, encoding="utf-8", xml_declaration=True)
