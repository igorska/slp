"""Analyze VIN lengths in the source NHTSA data."""
import pandas as pd
from pathlib import Path
from collections import Counter
from ingestion.downloader import NHTSADownloader


def analyze_vin_lengths(data_path: Path, sample_size: int = None):
    """Analyze VIN lengths in the complaints file."""
    print(f"\nAnalyzing VIN lengths in {data_path.name}...")
    if sample_size:
        print(f"Reading first {sample_size:,} rows...")
    else:
        print("Reading entire file...")
    
    vin_lengths = Counter()
    vin_examples = {}  # Store examples for each length
    
    chunk_size = 10000
    rows_processed = 0
    rows_with_vin = 0
    
    try:
        for chunk in pd.read_csv(
            data_path,
            chunksize=chunk_size,
            sep='\t',
            encoding='latin-1',
            header=None,
            on_bad_lines='skip',
            engine='python',
            quoting=3,
            quotechar=None
        ):
            for _, row in chunk.iterrows():
                rows_processed += 1
                
                # VIN is at field index 14 (0-indexed)
                if len(row) > 14:
                    vin = str(row.iloc[14]).strip() if pd.notna(row.iloc[14]) else ""
                    
                    if vin and vin not in ['', 'UNK', 'UNKNOWN', 'N/A', 'NA']:
                        vin_len = len(vin)
                        vin_lengths[vin_len] += 1
                        rows_with_vin += 1
                        
                        # Store example for each length (up to 5 examples per length)
                        if vin_len not in vin_examples or len(vin_examples[vin_len]) < 5:
                            if vin_len not in vin_examples:
                                vin_examples[vin_len] = []
                            vin_examples[vin_len].append(vin)
                
                if sample_size and rows_processed >= sample_size:
                    break
            
            if sample_size and rows_processed >= sample_size:
                break
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    print(f"\n{'='*60}")
    print(f"VIN Length Analysis (from {rows_processed:,} total rows, {rows_with_vin:,} rows with VINs)")
    print(f"{'='*60}")
    print(f"\n{'Length':<10} {'Count':<15} {'Percentage':<15} {'Examples'}")
    print(f"{'-'*60}")
    
    total = sum(vin_lengths.values())
    
    for length in sorted(vin_lengths.keys()):
        count = vin_lengths[length]
        percentage = (count / total * 100) if total > 0 else 0
        examples = ", ".join(vin_examples.get(length, [])[:3])
        print(f"{length:<10} {count:<15,} {percentage:<15.2f}% {examples}")
    
    print(f"\n{'='*60}")
    print(f"Total VINs found: {total:,}")
    print(f"VINs with exactly 17 characters: {vin_lengths.get(17, 0):,} ({vin_lengths.get(17, 0)/total*100:.2f}%)")
    print(f"VINs with less than 17 characters: {sum(vin_lengths[k] for k in vin_lengths.keys() if k < 17):,} ({sum(vin_lengths[k] for k in vin_lengths.keys() if k < 17)/total*100:.2f}%)")
    print(f"VINs with more than 17 characters: {sum(vin_lengths[k] for k in vin_lengths.keys() if k > 17):,} ({sum(vin_lengths[k] for k in vin_lengths.keys() if k > 17)/total*100:.2f}%)")
    print(f"{'='*60}\n")
    
    # Show some examples of 11-character VINs (most common)
    if 11 in vin_examples:
        print(f"\nSample 11-character VINs (most common):")
        for vin in vin_examples[11][:10]:
            print(f"  {vin}")
        print()


def main():
    """Download data and analyze VIN lengths."""
    print("Downloading and extracting NHTSA complaints data...")
    
    downloader = NHTSADownloader(data_dir="data")
    complaints_path = downloader.download_complaints(force=False)
    
    if not complaints_path.exists():
        print(f"Error: Could not find complaints file at {complaints_path}")
        return
    
    print(f"\nFile size: {complaints_path.stat().st_size / (1024*1024):.2f} MB")
    
    # Analyze VIN lengths - check entire file
    print("\nAnalyzing entire file (this may take a few minutes)...")
    analyze_vin_lengths(complaints_path, sample_size=None)


if __name__ == "__main__":
    main()
