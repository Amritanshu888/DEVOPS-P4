import os
import kagglehub ## Used to download the dataset into our project directory from the kaggle hub
import shutil  ## In-built library in python
from src.logger import get_logger
from src.custom_exception import CustomException
from config.data_ingestion_config import *
import zipfile ## This is also in-built bcoz if u download from the kagglehub it gets downloaded in the form of zip 

logger = get_logger(__name__)  ## Initialize ur logger

class DataIngestion:

    def __init__(self,dataset_name:str , target_dir:str):
        self.dataset_name = dataset_name
        self.target_dir = target_dir

    def create_raw_dir(self):
        raw_dir = os.path.join(self.target_dir,"raw")  ## U will check whether artifacts raw dir exists or not
        if not os.path.exists(raw_dir): ## If not exists
            try:
                os.makedirs(raw_dir) ## If not exists it will create that path
                logger.info(f"Created the {raw_dir}")
            except Exception as e:
                logger.error("Error while creating directory..")
                raise CustomException("Failed to create raw dir" , e)
        return raw_dir
    
    def extract_images_and_labels(self,path:str , raw_dir:str): ## As from the dataset we want images and labels only
        try:
            if path.endswith('.zip'):
                logger.info("Extracting zip file")

                with zipfile.ZipFile(path , 'r') as zip_ref:
                    zip_ref.extractall(path)

            images_folder = os.path.join(path,"Images")
            labels_folder = os.path.join(path,"Labels")

            if os.path.exists(images_folder):
                shutil.move(images_folder,os.path.join(raw_dir,"Images"))
                logger.info("Images moved sucesfully..")
            else:
                logger.info("Imagees folder dont exist..")

            if os.path.exists(labels_folder):
                shutil.move(labels_folder,os.path.join(raw_dir,"Labels"))
                logger.info("Labels moved sucesfully..")
            else:
                logger.info("Labels folder dont exist..")
        
        except Exception as e:
                logger.error("Error while extracting .")
                raise CustomException("Error while extracting.." , e)
    
    def download_datset(self,raw_dir:str):
        try:
            path = kagglehub.dataset_download(self.dataset_name) ## This part(line) of code i.e. about how to download is available on the kaggle page for this particular dataset.
            logger.info(f"Download the data from {path}")

            self.extract_images_and_labels(path , raw_dir)

        except Exception as e:
                logger.error("Error while downlaoding data")
                raise CustomException("Erro while downloading data" , e)
        
    def run(self):
        try:
            raw_dir = self.create_raw_dir()
            self.download_datset(raw_dir)

        except Exception as e:
                logger.error("Error while data ingestion pipeline")
                raise CustomException("Error while data ingestion pipeline" , e)
        
if __name__=="__main__":
     data_ingestion = DataIngestion(DATASET_NAME,TARGET_DIR)  ## Object for our DataIngestion class
     data_ingestion.run()

## Open the terminal: python src/data_ingestion.py     

        


                