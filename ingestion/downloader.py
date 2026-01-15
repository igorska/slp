"""Download NHTSA data files."""
import requests
import zipfile
from pathlib import Path


class NHTSADownloader:
    """Downloads NHTSA complaints and recalls data."""
    
    def __init__(self, data_dir: str | None = None):
        self.data_dir = Path(data_dir) if data_dir else Path("data")
        self.data_dir.mkdir(exist_ok=True)
        self.complaints_url = "https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip"
        self.recalls_post_2010_url = "https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip"
        self.recalls_pre_2010_url = "https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_PRE_2010.zip"
    
    def download_complaints(self, force: bool = False) -> Path:
        """Download NHTSA complaints data (tab-separated .txt format)."""
        zip_path = self.data_dir / "FLAT_CMPL.zip"
        data_path = self.data_dir / "FLAT_CMPL.txt"  # Standard: .txt for complaints
        
        # Check if data file already exists
        if data_path.exists() and not force:
            print(f"Complaints data already exists at {data_path}")
            return data_path
        
        print(f"Downloading complaints data from {self.complaints_url}...")
        response = requests.get(self.complaints_url, stream=True)
        response.raise_for_status()
        
        with open(zip_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Extracting {zip_path}...")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(self.data_dir)
        
        # Find the extracted file (NHTSA provides .txt format)
        txt_files = list(self.data_dir.glob("FLAT_CMPL*.txt"))
        if txt_files:
            extracted_file = txt_files[0]
            # Rename to standard name if needed
            if extracted_file.name != "FLAT_CMPL.txt":
                extracted_file.rename(data_path)
            print(f"Complaints data ready at {data_path}")
            return data_path
        
        raise FileNotFoundError(f"Could not find extracted complaints file. Files in {self.data_dir}: {list(self.data_dir.glob('FLAT_CMPL*'))}")
    
    def download_recalls(self, force: bool = False) -> list[Path] | None:
        """Download NHTSA recalls data (TAB-delimited .txt format).
        
        Downloads both PRE_2010 and POST_2010 recall files and returns list of paths.
        """
        post_2010_path = self.data_dir / "FLAT_RCL_POST_2010.txt"
        pre_2010_path = self.data_dir / "FLAT_RCL_PRE_2010.txt"
        
        if post_2010_path.exists() and pre_2010_path.exists() and not force:
            print(f"Recalls data already exists at {post_2010_path} and {pre_2010_path}")
            return [pre_2010_path, post_2010_path]
        
        downloaded_paths = []
        
        # Download POST_2010 recalls
        print(f"Downloading POST-2010 recalls from {self.recalls_post_2010_url}...")
        try:
            zip_path = self.data_dir / "FLAT_RCL_POST_2010.zip"
            response = requests.get(self.recalls_post_2010_url, stream=True, timeout=60)
            response.raise_for_status()
            
            with open(zip_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"Extracting {zip_path}...")
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(self.data_dir)
            
            # Find the extracted .txt file
            txt_files = list(self.data_dir.glob("FLAT_RCL_POST_2010*.txt"))
            if txt_files:
                extracted_file = txt_files[0]
                if extracted_file.name != "FLAT_RCL_POST_2010.txt":
                    extracted_file.rename(post_2010_path)
                downloaded_paths.append(post_2010_path)
                print(f"POST-2010 recalls data ready at {post_2010_path}")
            else:
                print(f"⚠️  Warning: Could not find POST-2010 recalls file in {zip_path}")
        except Exception as e:
            print(f"⚠️  Warning: Error downloading POST-2010 recalls: {e}")
        
        # Download PRE_2010 recalls
        print(f"Downloading PRE-2010 recalls from {self.recalls_pre_2010_url}...")
        try:
            zip_path = self.data_dir / "FLAT_RCL_PRE_2010.zip"
            response = requests.get(self.recalls_pre_2010_url, stream=True, timeout=60)
            response.raise_for_status()
            
            with open(zip_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"Extracting {zip_path}...")
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(self.data_dir)
            
            # Find the extracted .txt file
            txt_files = list(self.data_dir.glob("FLAT_RCL_PRE_2010*.txt"))
            if txt_files:
                extracted_file = txt_files[0]
                if extracted_file.name != "FLAT_RCL_PRE_2010.txt":
                    extracted_file.rename(pre_2010_path)
                downloaded_paths.append(pre_2010_path)
                print(f"PRE-2010 recalls data ready at {pre_2010_path}")
            else:
                print(f"⚠️  Warning: Could not find PRE-2010 recalls file in {zip_path}")
        except Exception as e:
            print(f"⚠️  Warning: Error downloading PRE-2010 recalls: {e}")
        
        if not downloaded_paths:
            print("⚠️  Warning: Could not download any recalls data. Continuing with complaints only.")
            return None
        
        return downloaded_paths
    
    def download_all(self, force: bool = False) -> tuple[Path, list[Path] | None]:
        """Download both complaints and recalls data."""
        complaints_path = self.download_complaints(force=force)
        recalls_paths = self.download_recalls(force=force)
        return complaints_path, recalls_paths
