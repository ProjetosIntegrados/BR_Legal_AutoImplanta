from dataclasses import dataclass

import numpy as np


@dataclass
class BoundingBox:
    posicao: np.ndarray
    largura: float
    altura: float
    angulo: float