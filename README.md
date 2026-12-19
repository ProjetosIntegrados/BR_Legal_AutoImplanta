# BR Legal AutoImplanta

> [!WARNING]
> Este projeto foi desenvolvido por estudantes no contexto de uma disciplina de graduação e possui finalidade exclusivamente educacional. Os resultados não foram necessariamente validados para uso profissional e devem ser utilizados com cautela e verificados independentemente.

## Descrição

Ferramenta para automatizar a implantação de placas de sinalização vertical e a geração de suas respectivas legendas em desenhos do AutoCAD, com base nas informações das planilhas de necessidades do Programa BR Legal 2.

## Instalação

Descreva os requisitos e os procedimentos necessários para instalar o projeto.

Por exemplo:

```bash
poetry install
````

```bash
pyproj>=3.6
```

## Uso

A partir dos arquivo gerados pelo programa Civil3D:
Insira os arquivos BASE_Eixo.dwg, Suporte.dwg, Suporte2.dwg na pasta Bases.
Insira o arquivo 21_Necessidades de Sinalização Vertical.xlsm na pasta Planilhas.
Insira os blocos na pasta Blocos.

Execute main.py.

O resultado estará na pasta Resultado


## Exemplos

Descreva ou indique os exemplos disponíveis no diretório [`exemplos/`](exemplos/).

## Testes

Os testes automatizados estão no diretório [`tests/`](tests/).

Para executá-los:

```bash
poetry run pytest
```

## Estrutura do projeto

```text
.
├── src/
│   ├── brlegal/
│   │   ├── __init__.py
│   │   ├── bloco.py
│   │   ├── bounding_box.py
│   │   ├── catalogo_codigos.py
│   │   ├── eixo.py
│   │   ├── enums.py
│   │   ├── erros.py
│   │   ├── leitor_cadastro.py
│   │   ├── main.py
│   │   ├── placa.py
│   │   └── utilitarios.py
│   ├── Bases/
│   ├── Blocos/
│   ├── Planilhas/
│   └── Resultado/
├── tests/
│   ├──teste_eixo.py
│   ├──teste_leitura.py
│   ├──teste_projecao.py
│   └── .gitkeep
├── exemplos/
│   └── .gitkeep
├── docs/
│   └── .gitkeep
├── output/
│   └── relatorio_projecao.csv
├── INSTRUCOES_TEMPLATE.md
├── README.md
├── LICENSE
├── pyproject.toml
├── poetry.lock
└── .gitignore
```

## Desenvolvimento

Descreva informações relevantes para desenvolver, modificar ou contribuir com o projeto.

## Autores

**Alunos**

* Gabriel Hubert Silva
* Nicole Dal Moro Longo

**Professores orientadores**

* Felipe Pinto da Motta Quevedo
* Felipe Schaedler de Almeida

## Referências

Liste as normas, livros, artigos, documentação, códigos ou outras fontes utilizadas no desenvolvimento do projeto.

## Licença

Este projeto está distribuído sob a licença MIT. Consulte o arquivo [`LICENSE`](LICENSE).

```
