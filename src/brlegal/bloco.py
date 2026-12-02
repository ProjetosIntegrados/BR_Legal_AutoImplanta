from pathlib import Path

import dwgtodxf
import ezdxf
import ezdxf.bbox
import numpy as np
from ezdxf import xref
from ezdxf.document import Drawing

from .bounding_box import BoundingBox


class Bloco:
    def __init__(self, caminho_dwg: Path) -> None:
        self.caminho_dwg = caminho_dwg
        if not self.caminho_dwg.is_file():
            raise FileNotFoundError(
                f"Arquivo DWG não encontrado: {self.caminho_dwg}"
            )

        self.caminho_dxf = dwgtodxf.to_dxf(self.caminho_dwg)
        doc = ezdxf.readfile(self.caminho_dxf)
        extents = ezdxf.bbox.extents(doc.modelspace())
        if not extents.has_data:
            raise ValueError(
                f"O arquivo DWG não contém entidades com geometria: "
                f"{self.caminho_dwg}"
            )

        largura = extents.extmax.x - extents.extmin.x
        altura = extents.extmax.y - extents.extmin.y
        posicao = np.array(
            [
                (extents.extmin.x + extents.extmax.x) / 2,
                0,
            ],
            dtype=float,
        )
        self.bounding_box = BoundingBox(
            posicao=posicao,
            largura=largura,
            altura=altura,
            angulo=0.0,
        )

    def anexar(
        self,
        doc: Drawing,
        block_name: str,
        insert: tuple[float, float],
        rotation: float,
        scale: float = 1.0,
    ) -> None:
        xref.attach(
            doc,
            filename=self.caminho_dwg,
            block_name=block_name,
            insert=insert,
            rotation=rotation,
            scale=scale,
        )