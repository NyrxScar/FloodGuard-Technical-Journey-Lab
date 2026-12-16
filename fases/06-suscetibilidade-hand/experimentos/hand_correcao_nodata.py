#!/usr/bin/env python3
"""Reprocessa o HAND da Fase 6 com o NoData corrigido e compara com o original.

Problema (revisão técnica R9): no recorte do DEM (célula "Parte 6" do notebook
HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb), `rasterio.mask` preenche a área fora da
bacia com o NoData da fonte (-9999), mas o arquivo é gravado declarando
nodata = -32768. O WhiteboxTools passa a tratar -9999 como elevação real.

Correção aplicada aqui (equivalente a declarar o NoData da fonte no recorte):
    pixels == -9999 no DEM recortado  ->  -32768 (o NoData declarado).

Os passos e parâmetros do HAND são os mesmos da célula 28 do notebook:
fill_depressions_wang_and_liu -> d8_pointer -> d8_flow_accumulation(cells)
-> extract_streams(threshold=2000) -> elevation_above_stream.
A classificação e o recorte final repetem a célula 29 (EPSG:3857, clip pela
união das ottobacias, limiares 3/10/25 m).

Uso:
    python hand_correcao_nodata.py --hand-dir ../hand --work <pasta-de-trabalho> \
        --out resultados-hand
Requer: rasterio, rioxarray, geopandas, numpy, whitebox (requirements da Fase 6).
O DEM recortado (outputs_dem/dem_contrib_clipped.tif) não é versionado.
"""
import argparse, json, shutil, time
from pathlib import Path

import numpy as np
import rasterio
import rioxarray as rxr
import geopandas as gpd

CLASSES = ["ALTA (<=3 m)", "MEDIA (3-10 m)", "BAIXA (10-25 m)", "MUITO BAIXA (>25 m)"]


def run_hand(wbt, dem: Path, out: Path, threshold=2000):
    out.mkdir(parents=True, exist_ok=True)
    f = {k: str(out / f"{k}.tif") for k in
         ["dem_filled", "flow_dir", "flow_acc", "streams", "hand"]}
    wbt.fill_depressions_wang_and_liu(dem=str(dem), output=f["dem_filled"])
    wbt.d8_pointer(dem=f["dem_filled"], output=f["flow_dir"])
    wbt.d8_flow_accumulation(i=f["dem_filled"], output=f["flow_acc"], out_type="cells")
    wbt.extract_streams(flow_accum=f["flow_acc"], output=f["streams"], threshold=threshold)
    wbt.elevation_above_stream(dem=f["dem_filled"], streams=f["streams"], output=f["hand"])
    return Path(f["hand"])


def classify(hand_path: Path, union):
    r = (rxr.open_rasterio(hand_path, masked=True).squeeze("band", drop=True)
         .astype("float32").rio.reproject(3857))
    r = r.rio.clip(union.geometry, union.crs, drop=True)
    a = r.values
    valid = np.isfinite(a)
    cls = np.full(a.shape, 255, np.uint8)
    cls[valid & (a <= 3)] = 0
    cls[valid & (a > 3) & (a <= 10)] = 1
    cls[valid & (a > 10) & (a <= 25)] = 2
    cls[valid & (a > 25)] = 3
    return a, cls


def stats(a, cls):
    n = int((cls != 255).sum())
    out = {"pixels_validos": n,
           "hand_min_m": float(np.nanmin(a)), "hand_max_m": float(np.nanmax(a)),
           "pixels_hand_maior_1000m": int(np.nansum(a > 1000)),
           "classes": {}}
    for i, name in enumerate(CLASSES):
        k = int((cls == i).sum())
        out["classes"][name] = {"pixels": k, "percentual": round(100 * k / n, 2)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hand-dir", default="../hand")
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", default="resultados-hand")
    a = ap.parse_args()
    hand_dir, work, out = Path(a.hand_dir), Path(a.work), Path(a.out)
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)

    dem_orig = hand_dir / "outputs_dem" / "dem_contrib_clipped.tif"
    hand_orig = hand_dir / "outputs_hand" / "hand.tif"
    union = gpd.read_file(hand_dir / "outputs_dem" / "ottobacias_blumenau_union.gpkg").to_crs(3857)

    # 1) DEM corrigido
    dem_fix = work / "dem_contrib_clipped_nodata_corrigido.tif"
    with rasterio.open(dem_orig) as src:
        dem = src.read(1); meta = src.meta.copy()
        n9999 = int((dem == -9999).sum()); ndecl = int((dem == src.nodata).sum())
        dem[dem == -9999] = int(src.nodata)
        with rasterio.open(dem_fix, "w", **meta) as dst:
            dst.write(dem, 1)

    # 2) HAND corrigido (WhiteboxTools)
    import whitebox
    wbt = whitebox.WhiteboxTools(); wbt.set_verbose_mode(False)
    t0 = time.time()
    hand_fix = run_hand(wbt, dem_fix.resolve(), (work / "hand_corrigido").resolve())
    secs = round(time.time() - t0, 1)

    # 3) Comparação, na mesma grade e no mesmo recorte
    a0, c0 = classify(hand_orig, union)
    a1, c1 = classify(hand_fix, union)
    assert c0.shape == c1.shape
    both = (c0 != 255) & (c1 != 255)
    trans = {f"{CLASSES[i]} -> {CLASSES[j]}": int(((c0 == i) & (c1 == j)).sum())
             for i in range(4) for j in range(4) if i != j and ((c0 == i) & (c1 == j)).any()}
    res = {
        "dem": {"pixels_-9999_no_recorte": n9999, "pixels_com_nodata_declarado_-32768": ndecl},
        "hand_original_entregue": stats(a0, c0),
        "hand_corrigido": stats(a1, c1),
        "comparacao": {
            "pixels_validos_em_ambos": int(both.sum()),
            "pixels_que_mudaram_de_classe": int((both & (c0 != c1)).sum()),
            "percentual_que_mudou": round(100 * float((both & (c0 != c1)).sum()) / int(both.sum()), 3),
            "validos_so_no_original": int(((c0 != 255) & (c1 == 255)).sum()),
            "validos_so_no_corrigido": int(((c0 == 255) & (c1 != 255)).sum()),
            "transicoes": trans,
        },
        "segundos_whitebox": secs,
    }
    (out / "comparacao-hand-original-x-corrigido.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False))
    np.save(work / "classes_original.npy", c0); np.save(work / "classes_corrigido.npy", c1)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
