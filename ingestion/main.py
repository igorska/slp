"""Main entry point for data ingestion."""
import argparse
from ingestion.downloader import NHTSADownloader
from ingestion.processor import NHTSAProcessor
from ingestion.loader import NHTSALoader


def main():
    parser = argparse.ArgumentParser(description="Ingest NHTSA data")
    parser.add_argument("--force", action="store_true", help="Force re-download")
    parser.add_argument("--limit", type=int, help="Limit number of records to process")
    parser.add_argument("--data-dir", type=str, default="data", help="Data directory")
    
    args = parser.parse_args()
    
    # Download
    downloader = NHTSADownloader(data_dir=args.data_dir)
    complaints_path, recalls_paths = downloader.download_all(force=args.force)
    
    # Process
    processor = NHTSAProcessor()
    complaints = processor.process_complaints(complaints_path, limit=args.limit)
    
    recalls = []
    if recalls_paths:
        recalls = processor.process_recalls(recalls_paths, limit=args.limit)
    else:
        print("⚠️  Skipping recalls processing (data not available)")
    
    # Load
    loader = NHTSALoader()
    loader.load_all(complaints, recalls)
    
    print("Ingestion complete!")


if __name__ == "__main__":
    main()
