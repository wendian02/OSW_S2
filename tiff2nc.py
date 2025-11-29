
import numpy as np
import rasterio
import xarray as xr
from rasterio.transform import xy
import pyproj


def tiff2nc(tiff_fn, l2W_fn, out_nc):
    # 读取 GeoTIFF 文件
    with rasterio.open(tiff_fn) as src:
        data = src.read(1).astype("float32")  # 读取所有波段（返回 numpy 数组）
        profile = src.profile  # 元信息（投影、分辨率、波段数等）
        transform = src.transform  # 仿射变换矩阵
        crs = src.crs  # 坐标参考系统
        nodata = src.nodata
        height, width = src.height, src.width

    # NoData
    if nodata is not None:
        data = np.where(data == nodata, np.nan, data)
    data = data/100 # normalize to 0-1

    # mask l2flags
    with xr.open_dataset(L2W_fn) as ds:
        l2_flags = ds['l2_flags'].values
    data[(l2_flags != 0) & (l2_flags != 8)] = np.nan  # cloud mask using l2_flags


    # coordinates
    cols, rows = np.meshgrid(np.arange(src.width), np.arange(src.height))
    x, y = map(np.asarray, xy(src.transform, rows, cols, offset="center"))

    # project
    wgs84 = pyproj.CRS.from_epsg(4326)
    if crs and not crs.is_geographic:
        lon, lat = pyproj.Transformer.from_crs(crs, wgs84, always_xy=True).transform(x, y)
    else:
        lon, lat = x, y


    ds = xr.Dataset(
        {'water_type': (("y", "x"), data)},
        coords={"lat": (("y", "x"), lat), "lon": (("y", "x"), lon)}
    )
    ds["transverse_mercator"] = xr.DataArray(0)
    ds["transverse_mercator"].attrs["crs_wkt"] = crs.to_wkt() if crs else ""
    ds.to_netcdf(out_nc)




if __name__ == "__main__":

    L2W_fn = r"/Volumes/DATA/Sentinel-2/Anegada/2025-01-18/S2B_MSI_2025_01_18_14_57_23_20QLF_L2W_GEE_2025-01-18.nc"
    tiff_fn = r"/Volumes/DATA/Sentinel-2/Anegada/2025-01-18/output-osw/S2B_MSI_2025_01_18_14_57_23_20QLF_L2R_GEE_2025-01-18_OSW_ODW.tif"
    ofile = r"/Volumes/DATA/Sentinel-2/Anegada/2025-01-18/output-osw/water_type.nc"


    data = tiff2nc(tiff_fn, l2W_fn=L2W_fn, out_nc=ofile)

