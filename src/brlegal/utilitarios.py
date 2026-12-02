import numpy as np
from pyproj import Transformer

def vetor_unitario(ponto1, ponto2):
    v = np.array(ponto2[:2]) - np.array(ponto1[:2])
    return v / np.linalg.norm(v)


def angulo_vetor(ponto1, ponto2):
    v = np.array(ponto2[:2]) - np.array(ponto1[:2])
    return np.degrees(np.arctan2(v[1], v[0]))


def transformar_para_utm22s(longitude, latitude):
    transformer = Transformer.from_crs(
        "EPSG:4674",
        "EPSG:31982",
        always_xy=True,
    )
    return transformer.transform(longitude, latitude)

