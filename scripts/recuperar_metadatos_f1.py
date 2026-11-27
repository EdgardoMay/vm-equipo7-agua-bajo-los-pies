"""Fuentes primarias y listados acotados: no descarga colecciones completas."""
from recuperar_f1 import recover

URLS = {
    'opentopography_ficha.html': 'https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.112026.32616.1',
    'opentopography_laz_listado.xml': 'https://opentopography.s3.sdsc.edu/pc-bulk?list-type=2&prefix=MX13E_Britton/&max-keys=1000',
    'opentopography_metadatos.zip': 'https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/MX13E_Britton_metadata.zip',
    'nasa_gliht_politica.html': 'https://gliht.gsfc.nasa.gov/index.php?section=34',
    'nasa_norte_lidar_listado.html': 'https://glihtdata.gsfc.nasa.gov/files/G-LiHT/AMIGACarb_Yuc_Norte_NFI_Apr2013/lidar/',
    'heidicon_1264341.html': 'https://heidicon.ub.uni-heidelberg.de/detail/1264341',
    'heidicon_doi.html': 'https://doi.org/10.11588/heidicon/1264341',
    'inegi_elevaciones.html': 'https://www.inegi.org.mx/app/geo2/elevacionesmex/',
    'inegi_terminos_info.pdf': 'https://www.inegi.org.mx/contenidos/inegi/doc/terminos_info.pdf',
    'inegi_702825010165.html': 'https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=702825010165',
}

if __name__ == '__main__':
    for name, url in URLS.items():
        try:
            recover(url, 'metadatos/' + name, limit=2 * 1024 * 1024)
        except Exception as e:
            print('ERROR', name, repr(e), flush=True)
