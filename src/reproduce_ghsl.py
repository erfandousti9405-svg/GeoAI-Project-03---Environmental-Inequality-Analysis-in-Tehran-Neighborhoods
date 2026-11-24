import os, numpy as np,pandas as pd, geopandas as gpd, rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
from rasterio.enums import Resampling
from affine import Affine
from pathlib import Path
out=Path('/mnt/data/GeoAI_GHSL_Independent');out.mkdir(exist_ok=True)
g=gpd.read_file('/mnt/data/tehran_neighborhoods_final.gpkg');g['code']=g.code.astype(int)
m=pd.read_csv('/mnt/data/master_table_v2.csv');m['code']=m.code.astype(int)
a=pd.read_csv('/mnt/data/GeoAI_Builtup_Audit/Builtup_375_Formula_Comparison.csv');a['code']=a.code.astype(int)
rows=[]
with rasterio.open('/mnt/data/ghsl_built_2020_100m.tif') as src:
    gg=g.to_crs(src.crs)
    for i,r in gg.iterrows():
        geom=r.geometry
        bounds=geom.bounds
        win=from_bounds(*bounds,transform=src.transform).round_offsets().round_lengths()
        win=win.intersection(Window(0,0,src.width,src.height))
        vals=src.read(1,window=win)
        tr=src.window_transform(win)
        valid=(vals!=src.nodata)
        # supersample 4x boundary fraction (inside fraction of source pixel)
        factor=4
        mask=rasterize([(geom,1)],out_shape=(vals.shape[0]*factor,vals.shape[1]*factor),transform=tr*Affine.scale(1/factor,1/factor),fill=0,dtype='uint8',all_touched=False)
        frac=mask.reshape(vals.shape[0],factor,vals.shape[1],factor).mean(axis=(1,3))
        area_built=float(np.sum(vals.astype('float64')*frac*valid))
        area_covered=float(np.sum(frac*valid)*10000)
        polygon_area=float(geom.area)
        rows.append(dict(code=int(r.code),NAME_MAHAL=r.NAME_MAHAL,source_builtup_m2=area_built,polygon_area_equalarea_m2=polygon_area,valid_raster_area_m2=area_covered,builtup_pct_independent=area_built/polygon_area*100,source_coverage_ratio=area_covered/polygon_area))
        if (len(rows)%100)==0:print('done',len(rows),flush=True)
d=pd.DataFrame(rows).merge(a[['code','builtup_pct','pct_from_sum','pct_from_mean']],on='code',how='left')
d['difference_vs_existing_pctpoints']=d.builtup_pct_independent-d.builtup_pct
d['difference_vs_master_sum_pctpoints']=d.builtup_pct_independent-d.pct_from_sum
d.to_csv(out/'GHSL_Independent_375.csv',index=False)
print(d[['builtup_pct_independent','builtup_pct','difference_vs_existing_pctpoints','source_coverage_ratio']].describe().to_string())
print('>1pp',sum(d.difference_vs_existing_pctpoints.abs()>1),'outside 0-100',sum(~d.builtup_pct_independent.between(0,100)))
