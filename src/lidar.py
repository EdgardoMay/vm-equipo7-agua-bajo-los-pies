"""Subconjunto de puntos observados: índices deterministas, sin interpolación."""
import hashlib
from collections import Counter
import numpy as np
import laspy
from comun import entrada, json_salida, registrar_salida, PROCESADOS, REPO


def ejecutar(paso=10):
    if paso < 1:
        raise ValueError('Paso debe ser positivo')
    p,fuente=entrada('LIDAR_OT_L1S446')
    nube=laspy.read(p)
    xyz=np.column_stack((nube.x,nube.y,nube.z))
    assert np.isfinite(xyz).all()
    assert set(map(int,nube.classification)) <= {2,8}
    wkt=[v.string for v in nube.header.vlrs if hasattr(v,'string')]
    assert wkt and '32616' in wkt[0] and '5773' in wkt[0]
    indices=np.arange(0,len(nube.points),paso,dtype=np.uint32)
    origen=xyz.min(axis=0)
    seleccion=xyz[indices]
    relativo=seleccion-origen
    empaquetado=np.column_stack((relativo,nube.classification[indices])).astype('<f4')
    error=float(np.abs(empaquetado[:,:3].astype('float64')+origen-seleccion).max())
    assert error < 0.001
    destino=REPO/'visor_lidar'
    destino.mkdir(parents=True,exist_ok=True)
    binario=destino/'puntos.bin'
    binario.write_bytes(empaquetado.tobytes())
    registrar_salida(binario,len(indices))
    idx=PROCESADOS/'lidar_indices.npy'
    idx.parent.mkdir(parents=True,exist_ok=True)
    np.save(idx,indices,allow_pickle=False)
    registrar_salida(idx,len(indices))
    meta=dict(fuente_id=fuente['fuente_id'],titulo='Relieve observado en Yucatán',
        origen='NASA G-LiHT AMIGA-Carb 2013; reprocesamiento Britton 2026',
        doi='https://doi.org/10.5069/G9TH8JX9', licencia='CC BY 4.0',
        credito='Britton (2026), NASA Goddard G-LiHT, OpenTopography; apoyo UC_BearcatAI_2025',
        captura='abril–mayo 2013', publicacion='2026-11-04',crs='EPSG:32616 + EPSG:5773',
        unidades='metros',puntos_originales=len(xyz),puntos_publicables=len(indices),
        seleccion='índices 0, paso, 2×paso… del orden original; sin aleatoriedad ni interpolación',
        paso=paso,clases=dict(Counter(map(int,nube.classification[indices]))),
        formato='4 float32 little-endian por punto: este_relativo, norte_relativo, altura_relativa, clase',
        bytes=binario.stat().st_size,sha256=hashlib.sha256(binario.read_bytes()).hexdigest(),
        extension_metros=(xyz.max(axis=0)-origen).tolist(),error_maximo_conversion_m=error,
        advertencia='Superficie parcial al sur de Mérida; no representa cuevas ni profundidad del acuífero.')
    json_salida(destino/'metadatos.json',meta)
    json_salida(PROCESADOS/'lidar_transformacion_privada.json',
        dict(origen_utm_y_altura_m=origen.tolist(),crs_wkt=wkt[0],indices='lidar_indices.npy',
             formula='punto_relativo = observación_original[indice] - origen; conversión float32',
             error_maximo_m=error,sha256_fuente=hashlib.sha256(p.read_bytes()).hexdigest()))
    return dict(estado='lista_para_prueba_navegador',puntos=len(indices),bytes=binario.stat().st_size,
                metodo='Submuestreo determinista 1 de cada '+str(paso)+' observaciones; traslación reversible')
