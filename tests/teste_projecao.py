
from pathlib import Path
import csv
import sys

from src.brlegal.leitor_cadastro import LeitorCadastroVertical
from src.brlegal.eixo import EixoRodoviario


# ============================================================
# CONFIGURAÇÕES
# ============================================================

CAMINHO_EXCEL = Path(
    r"C:\Users\nicol\OneDrive\Documentos\UFRGS - Engenharia Civil\Projetos Integrados III\21_Necessidades de Sinalização Vertical.xlsm"
)

CAMINHO_DXF = Path(
    r"C:\Users\nicol\OneDrive\Documentos\UFRGS - Engenharia Civil\Projetos Integrados III\arquivo_teste.dxf"
)

CAMADA_EIXO = "BRLEGAL_EIXO"

PASTA_SAIDA = Path("output")
ARQUIVO_SAIDA = PASTA_SAIDA / "relatorio_projecao.csv"


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def valor_enum(valor):
    """Retorna o valor de um Enum ou o próprio conteúdo."""
    return valor.value if hasattr(valor, "value") else valor


def verificar_curvas(eixo):
    """
    Verifica se a polilinha possui segmentos curvos
    definidos por bulge.

    Esta versão do cálculo de projeção trabalha somente
    com segmentos retos.
    """

    curvas = []

    if eixo.eixo.dxftype() == "LWPOLYLINE":
        vertices = list(eixo.eixo.get_points("xyb"))

        for indice, vertice in enumerate(vertices):
            bulge = vertice[2]

            if abs(bulge) > 1e-10:
                curvas.append(indice)

    elif eixo.eixo.dxftype() == "POLYLINE":
        for indice, vertice in enumerate(eixo.eixo.vertices):
            bulge = vertice.dxf.get("bulge", 0)

            if abs(bulge) > 1e-10:
                curvas.append(indice)

    return curvas


# ============================================================
# EXECUÇÃO
# ============================================================

def main():

    print("\nBR LEGAL CAD - TESTE DE PROJEÇÃO DAS PLACAS")
    print("=" * 55)

    # --------------------------------------------------------
    # Verifica os arquivos
    # --------------------------------------------------------

    if not CAMINHO_EXCEL.exists():
        print(f"Planilha não encontrada: {CAMINHO_EXCEL}")
        return

    if not CAMINHO_DXF.exists():
        print(f"Arquivo DXF não encontrado: {CAMINHO_DXF}")
        return

    # --------------------------------------------------------
    # Carrega o eixo
    # --------------------------------------------------------

    print("\nCarregando eixo rodoviário...")

    try:
        eixo = EixoRodoviario(
            caminho_dxf=str(CAMINHO_DXF),
            camada_eixo=CAMADA_EIXO
        )

    except Exception as erro:
        print(f"Erro ao carregar eixo: {erro}")
        return

    print("Eixo carregado com sucesso.")
    print(f"Camada: {eixo.camada_eixo}")
    print(f"Vértices: {len(eixo.pontos)}")

    # --------------------------------------------------------
    # Verifica se existem curvas
    # --------------------------------------------------------

    curvas = verificar_curvas(eixo)

    if curvas:
        print("\nATENÇÃO: foram encontrados segmentos curvos.")
        print("Índices dos vértices com bulge:", curvas)
        print(
            "A projeção atual considera segmentos retos. "
            "O teste foi interrompido para evitar resultados "
            "geométricos imprecisos."
        )
        return

    print("Verificação de curvas: nenhum bulge identificado.")

    # --------------------------------------------------------
    # Lê o cadastro de placas
    # --------------------------------------------------------

    print("\nLendo cadastro de placas...")

    try:
        leitor = LeitorCadastroVertical(str(CAMINHO_EXCEL))
        placas = leitor.ler()

    except Exception as erro:
        print(f"Erro ao ler cadastro: {erro}")
        return

    print(f"\nPlacas válidas carregadas: {len(placas)}")

    if not placas:
        print("Nenhuma placa válida foi encontrada.")
        return

    # --------------------------------------------------------
    # Projeta as placas sobre o eixo
    # --------------------------------------------------------

    resultados = []
    erros = []

    print("\nProjetando placas sobre o eixo...")

    for indice, placa in enumerate(placas, start=1):

        try:
            projecao = eixo.projetar_ponto(
                x_placa=placa.x,
                y_placa=placa.y
            )

            resultados.append({
                "codigo_placa": placa.codigo_placa,
                "km": placa.km,
                "lado": valor_enum(placa.lado),
                "posicao": valor_enum(placa.posicao),
                "solucao": valor_enum(placa.solucao),
                "x_placa": placa.x,
                "y_placa": placa.y,
                "x_projetado": projecao.x,
                "y_projetado": projecao.y,
                "distancia_m": projecao.distancia,
                "angulo_graus": projecao.angulo_graus,
                "indice_segmento": projecao.indice_segmento,
            })

        except Exception as erro:
            erros.append({
                "codigo_placa": placa.codigo_placa,
                "km": placa.km,
                "erro": str(erro)
            })

        if indice % 20 == 0:
            print(f"Placas processadas: {indice}/{len(placas)}")

    # --------------------------------------------------------
    # Exporta CSV
    # --------------------------------------------------------

    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    if resultados:
        with open(
            ARQUIVO_SAIDA,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as arquivo:

            campos = resultados[0].keys()

            escritor = csv.DictWriter(
                arquivo,
                fieldnames=campos,
                delimiter=";"
            )

            escritor.writeheader()
            escritor.writerows(resultados)

    # --------------------------------------------------------
    # Resumo
    # --------------------------------------------------------

    print("\n" + "=" * 55)
    print("RESULTADO DO PROCESSAMENTO")
    print("=" * 55)

    print(f"Placas lidas: {len(placas)}")
    print(f"Projeções realizadas: {len(resultados)}")
    print(f"Erros de projeção: {len(erros)}")

    if resultados:
        distancias = [r["distancia_m"] for r in resultados]

        print(f"Menor distância: {min(distancias):.2f} m")
        print(f"Maior distância: {max(distancias):.2f} m")
        print(f"Distância média: {sum(distancias) / len(distancias):.2f} m")

        print(f"\nRelatório salvo em: {ARQUIVO_SAIDA.resolve()}")

    if erros:
        print("\nPlacas com erro:")

        for erro in erros:
            print(
                f"{erro['codigo_placa']} | "
                f"KM {erro['km']} | "
                f"{erro['erro']}"
            )

    print("\nProcessamento finalizado.")


if __name__ == "__main__":
    main()
