from pathlib import Path

import dwgtodxf
import ezdxf
import numpy as np


class Eixo:
    """Carrega o eixo da base CAD e cria seu traçado como polilinha."""

    def __init__(self, caminho_dwg: Path) -> None:
        self.caminho_dwg = caminho_dwg
        if not self.caminho_dwg.is_file():
            raise FileNotFoundError(
                f"Arquivo DWG não encontrado: {self.caminho_dwg}"
            )

        self.caminho_dxf = dwgtodxf.to_dxf(self.caminho_dwg)

        self.doc = ezdxf.readfile(self.caminho_dxf)
        self.camada = self._obter_camada()
        self.msp = self.doc.modelspace()

        linhas = self.msp.query(f'LINE[layer=="{self.camada}"]')
        self.pontos_centrais = self._ordenar_pontos_centrais(linhas)
        self.coordenadas = [
            (ponto.x, ponto.y) for ponto in self.pontos_centrais
        ]

    def _obter_camada(self) -> str:
        for layer in self.doc.layers:
            nome = layer.dxf.name
            if "PLA-ESTQ" in nome:
                return nome

        raise ValueError("Nenhuma camada contendo 'PLA-ESTQ' foi encontrada.")

    @staticmethod
    def _ordenar_pontos_centrais(linhas):
        pontos = [
            (linha.dxf.start + linha.dxf.end) / 2
            for linha in linhas
        ]
        if not pontos:
            raise ValueError("A camada do eixo não contém entidades LINE.")

        ordenados = [pontos.pop(0)]
        while pontos:
            ultimo = ordenados[-1]
            indice = min(
                range(len(pontos)),
                key=lambda i: ultimo.distance(pontos[i]),
            )
            ordenados.append(pontos.pop(indice))

        return ordenados

    def ponto_mais_proximo(self, ponto):
        p = np.array(ponto[:2], dtype=float)

        menor_distancia = float("inf")
        ponto_proximo = None

        for a, b in zip(
            self.pontos_centrais[:-1],
            self.pontos_centrais[1:],
        ):
            a = np.array([a.x, a.y], dtype=float)
            b = np.array([b.x, b.y], dtype=float)

            ab = b - a
            comprimento2 = np.dot(ab, ab)

            if comprimento2 == 0:
                projecao = a
            else:
                t = np.dot(p - a, ab) / comprimento2
                t = np.clip(t, 0, 1)
                projecao = a + t * ab

            distancia = np.linalg.norm(p - projecao)

            if distancia < menor_distancia:
                menor_distancia = distancia
                ponto_proximo = projecao

        return tuple(ponto_proximo) if ponto_proximo is not None else None