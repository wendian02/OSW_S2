
import sys
from opticallyshallowdeep.run_L2R import run


file_L2R = '/Volumes/DATA/Sentinel-2/Dongsha/2025-08-07/S2A_MSI_2025_08_07_02_41_43_50QMH_L2R_GEE_2025-08-07.nc'
folder_out = '/Volumes/DATA/Sentinel-2/Dongsha/2025-08-07/output-osw'
run(folder_out, file_L2R, to_log=False)









