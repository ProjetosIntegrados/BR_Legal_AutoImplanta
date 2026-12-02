from math import hypot
from pathlib import Path
from pydoc import doc
from brlegal.bloco import Bloco
from brlegal.enums import Solucao
from brlegal.eixo import Eixo
from brlegal.leitor_cadastro import LeitorCadastroVertical
from brlegal.utilitarios import (
    angulo_vetor,
    transformar_para_utm22s,
    vetor_unitario,
)

import dwgtodxf
import ezdxf

DESLOCAMENTO_PLACA_METROS = 50.0


def main() -> None:
    caminho_raiz = Path(__file__).resolve().parents[1]
    eixo = Eixo(caminho_raiz / "Bases" / "BASE_Eixo2.dwg")

    leitor = LeitorCadastroVertical(caminho_raiz / "Planilhas" / "21_Necessidades de Sinalização Vertical2.xlsm")
    placas = leitor.ler()

    doc = ezdxf.readfile(eixo.caminho_dxf)
    msp = doc.modelspace()

    pontos_placas = []
    blocos_suporte: dict[int, Bloco] = {}

    numero_bloco=0
    for placa in placas:
        numero_bloco += 1
        
        posicao_suporte = transformar_para_utm22s(
            placa.longitude,
            placa.latitude
        )
        
        pontos_placas.append(posicao_suporte)

        ponto_proximo = eixo.ponto_mais_proximo(posicao_suporte)
        direcao = vetor_unitario(ponto_proximo, posicao_suporte)
        angulo = angulo_vetor(ponto_proximo, posicao_suporte)

        # Insere os Suportes das placas, caso haja informação sobre a quantidade de suportes
        quantidade_suporte = placa.quantidade_suporte
        if quantidade_suporte == 1:
            caminho_suporte = caminho_raiz / "Bases" / "Suporte.dwg"
        elif quantidade_suporte == 2:
            caminho_suporte = caminho_raiz / "Bases" / "Suporte2.dwg"
        else:
            print(
                f"Placa {placa.codigo_placa} ignorada: não há informação sobre "
                f"o suporte. "
            )
            continue

        caminho_bloco = (caminho_raiz / "Blocos2" / f"{placa.obter_nome_bloco()}.dwg")
        try:
            # Evita recriar o bloco do suporte se ele já foi criado anteriormente
            if quantidade_suporte not in blocos_suporte:
                blocos_suporte[quantidade_suporte] = Bloco(caminho_suporte)
            bloco_placa = Bloco(caminho_bloco)
        except FileNotFoundError as erro:
            print(f"Placa {placa.codigo_placa} ignorada: {erro}")
            continue

        blocos_suporte[quantidade_suporte].anexar(
            doc,
            block_name="Bloco_Suporte" + str(numero_bloco),
            insert=posicao_suporte,
            rotation=angulo,
        )

        deslocamento = (DESLOCAMENTO_PLACA_METROS * direcao[0], DESLOCAMENTO_PLACA_METROS * direcao[1])

        posicao_placa = (
            posicao_suporte[0] + deslocamento[0] ,
            posicao_suporte[1] + deslocamento[1] ,
        )
        msp.add_line(
            posicao_suporte,
            posicao_placa,
            dxfattribs={"color": 1},
        )

        bloco_placa.anexar(
            doc,
            block_name="Bloco_Placa" + str(numero_bloco),
            insert=posicao_placa,
            rotation=angulo,
            scale=0.01,
        )


        
    caminho_output = caminho_raiz / "Bases" / "estrada_com_tracado.dxf" 
    doc.saveas(caminho_output)

    # for placa in placas:
    #     print(placa)
    #     print()

    # print(f"Total de placas lidas: {len(placas)}")

if __name__ == "__main__":
    main()


# E-2.dxf