import sys, os, gc, time
import tifffile as tif
# from importlib.metadata import version

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from opticallyshallowdeep.make_multiband_image import make_multiband_image
from opticallyshallowdeep.check_transpose import check_transpose

from opticallyshallowdeep.process_as_strips import process_as_strips
from opticallyshallowdeep.parse_string import parse_string

from opticallyshallowdeep.write_georef_image import write_georef_image
from opticallyshallowdeep.netcdf_to_multiband_geotiff import netcdf_to_multiband_geotiff
from opticallyshallowdeep.make_vertical_strips import make_vertical_strips
from opticallyshallowdeep.cloud_mask import cloud_mask

def run(folder_out, file_L2R = None, to_log=True):
    
    
    # folder_out: if not exist -> create it 
    if not os.path.exists(folder_out):
        os.makedirs(folder_out)
    
    ### Print all metadata/settings and save them in a txt file
    if to_log: 
        # Start logging in txt file
        orig_stdout = sys.stdout
        
        
        log_base = 'OSD_log_'+ os.path.basename(file_L2R).replace('.nc','.txt')
        log_file = os.path.join(folder_out,log_base)

        class Logger:
            def __init__(self, filename):
                self.console = sys.stdout
                self.file = open(filename, 'w')
                self.file.flush()
            def write(self, message):
                self.console.write(message)
                self.file.write(message)
            def flush(self):
                self.console.flush()
                self.file.flush()
    
        sys.stdout = Logger(log_file)
    
    # Metadata
    print('\n=== ENVIRONMENT ===')
    # print('OSD version: ' + str(version('opticallyshallowdeep')))
    print('Start time: ' + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))
    print('file_L2R: ' + str(file_L2R))
    print('folder_out: ' + str(folder_out))
    print('\n=== PRE-PROCESSING ===')
    
    
    # Columns 
    GTOA_model_columns=['long', 'lat_abs', 'B2-w_15_sd', 'B3-w_3_sd', 'B3-w_7_avg', 'B3-w_9_avg', 'B3-w_11_sd', 'B3-w_15_sd', 'B4-w_5_avg', 'B4-w_11_sd', 'B4-w_13_avg', 'B4-w_13_sd', 'B4-w_15_sd', 'B5-w_13_sd', 'B5-w_15_sd', 'B8-w_9_sd', 'B8-w_13_sd', 'B8-w_15_sd', 'B11-w_9_avg', 'B11-w_15_sd']
    GACOLITE_model_columns= ['lat_abs', 'B1-w_15_sd', 'B2-w_1', 'B3-w_5_sd', 'B3-w_7_sd', 'B3-w_13_sd', 'B3-w_15_sd', 'B4-w_15_sd', 'B5-w_11_avg', 'B5-w_15_avg', 'B5-w_15_sd', 'B8-w_13_sd', 'B11-w_15_avg']       
    
    ### Take input path and identify model path 
    
    # If ACOLITE L2R is not provided 

        

    if_SR = True
    model = os.path.join('models', 'SR.h5')
    model_columns = GACOLITE_model_columns
    file_in = file_L2R
    
    # make multiband_image 
    image_path = netcdf_to_multiband_geotiff(file_L2R, folder_out)
         
    # make it a list of lists
    selected_columns = [parse_string(s) for s in model_columns]
    print('If input is SR product: ' +str(if_SR))
    model_path = os.path.join(os.path.dirname(__file__), model)    
    print('Trained model to use: ' +str(model_path))
    
    # read image
    image = tif.imread(image_path, dtype='int16') 
    
    # check 
    image=check_transpose(image)
    
    # make cloud mask 
    # img_cloud = cloud_mask(file_L1C)
    # cloud_list = make_vertical_strips(img_cloud)

    print('\n=== PREDICTING OSW/ODW ===')

    # create strips and process them -- make big RGB image
    RGB_img=process_as_strips(image, image_path, if_SR, model_path, selected_columns, model_columns, file_in, cloud_list=None) 
    
    # write as geotiff
    write_georef_image(image_path,RGB_img) 
    print("Image OSW/ODW completed, dimension: {}".format(RGB_img.shape))
    
    print('Finish time: ' + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))
    
    del RGB_img
    gc.collect()
    
    # stop logging 
    if to_log: sys.stdout = orig_stdout
    

if __name__ == "__main__":
    file_L2R = '/Volumes/DATA/Sentinel-2/Oahu/2025-02-18-sel/S2B_MSI_2025_02_18_21_09_26_04QFJ_L2R_GEE_2025-02-18.nc'
    folder_out = '/Volumes/DATA/Sentinel-2/Oahu/2025-02-18-sel/output-osw'
    run(folder_out, file_L2R, to_log=True)

