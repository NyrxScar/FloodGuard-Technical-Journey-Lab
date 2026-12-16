import { TileLayer } from "react-leaflet";

/**
 * Basemap escuro compartilhado pelo `/mapa` e pelo `MiniMap`.
 *
 * Até 2026-12 o projeto usava o CARTO `dark_all`, mas o CARTO passou a exigir
 * chave de API e os tiles chegavam como imagem "API KEY REQUIRED". A troca foi
 * para o Esri World Dark Gray, que não exige chave, em duas camadas: a base
 * (terreno, ruas, rios) e a de referência (nomes de cidades e bairros), que a
 * Esri publica separada. A base recebe a classe `basemap-dark` (index.css),
 * que a escurece para combinar com o shell navy e manter o contraste das
 * camadas HAND. A Esri só tem tiles até o zoom 16; acima disso o Leaflet
 * amplia os existentes em vez de mostrar tiles vazios.
 */
const ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas";
const MAX_NATIVE_ZOOM = 16;

export function DarkBasemap() {
  return (
    <>
      <TileLayer
        attribution='Tiles &copy; <a href="https://www.esri.com/">Esri</a> &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors'
        url={`${ESRI}/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}`}
        className="basemap-dark"
        maxNativeZoom={MAX_NATIVE_ZOOM}
      />
      <TileLayer
        url={`${ESRI}/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}`}
        maxNativeZoom={MAX_NATIVE_ZOOM}
      />
    </>
  );
}
