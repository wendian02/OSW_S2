import os
import numpy as np
import netCDF4 as nc
import matplotlib.pyplot as plt
import matplotlib
import matplotlib.colors as colors
import rasterio
import sys
import xarray as xr


def read_S2OSW_tiff(tiff_fn):
    # 读取 GeoTIFF 文件
    with rasterio.open(tiff_fn) as src:
        data = src.read(1)  # 读取所有波段（返回 numpy 数组）
        profile = src.profile  # 元信息（投影、分辨率、波段数等）
        transform = src.transform  # 仿射变换矩阵
        crs = src.crs  # 坐标参考系统
        nodata = src.nodata

    # 处理 NoData
    if nodata is not None:
        data = np.where(data == nodata, np.nan, data)
    data = data/100 # normalize to 0-1

    return data



if __name__ == "__main__":

    L2W_fn = r"/Volumes/DATA/Sentinel-2/Dongsha/2025-08-07/S2A_MSI_2025_08_07_02_41_43_50QMH_L2W_GEE_2025-08-07.nc"
    tiff_fn = r"/Volumes/DATA/Sentinel-2/Dongsha/2025-08-07/output-osw/S2A_MSI_2025_08_07_02_41_43_50QMH_L2R_GEE_2025-08-07_OSW_ODW.tif"
    ofile = r"/Volumes/DATA/Sentinel-2/Dongsha/2025-08-07/output-osw/water_type.png"

    with xr.open_dataset(L2W_fn) as ds:
        l2_flags = ds['l2_flags'].values

    data = read_S2OSW_tiff(tiff_fn)
    data[l2_flags != 0] = np.nan  # cloud mask using l2_flags

    # draw
    fig, ax = plt.subplots(figsize=(8, 6))
    matplotlib.rcParams['font.family'] = 'Arial'

    # depth
    colors_set = ['#E4F2F0', '#e3413c']  #
    cmap = colors.ListedColormap(colors_set)
    # treat pixels with values between 0 and 40 as ODW, and those between 60 and 100 as OSW (Richardson et al., 2024).
    bounds = [0, 0.6, 1]
    norm = colors.BoundaryNorm(bounds, cmap.N)


    im = ax.imshow(data, cmap=cmap, norm=norm)
    cbar = plt.colorbar(im, shrink=0.8)
    cbar.ax.set_yticks([0.25, 0.75])
    cbar.ax.set_yticklabels(['ODW', 'OSW'])
    cbar.ax.tick_params(labelsize=16, width=1.5)
    cbar.outline.set_linewidth(1.5)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(ofile, dpi=300, bbox_inches='tight')
    plt.show()
