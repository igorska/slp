"""Process NHTSA data files."""
import pandas as pd
from pathlib import Path
import re
from datetime import datetime


class NHTSAProcessor:
    """Processes NHTSA CSV data into structured format."""
    
    # Common component mappings
    COMPONENT_MAPPING = {
        "TRANSMISSION": ["transmission", "trans", "gearbox"],
        "ENGINE": ["engine", "motor", "powertrain"],
        "BRAKES": ["brake", "braking", "stop"],
        "STEERING": ["steering", "steer", "wheel"],
        "ELECTRICAL": ["electrical", "battery", "wiring", "electrical system"],
        "FUEL": ["fuel", "gas", "gasoline", "tank"],
        "SUSPENSION": ["suspension", "shock", "strut"],
        "AIR BAGS": ["air bag", "airbag", "srs"],
        "SEAT BELTS": ["seat belt", "seatbelt", "restraint"],
        "TIRES": ["tire", "tyre", "wheel"],
    }
    
    def __init__(self):
        self.processed_complaints = []
        self.processed_recalls = []
    
    def extract_component(self, description: str, component_field: str | None = None) -> str:
        """Extract component from description or component field."""
        if component_field:
            return component_field.upper()
        
        if not description:
            return "UNKNOWN"
        
        description_upper = description.upper()
        for component, keywords in self.COMPONENT_MAPPING.items():
            if any(keyword in description_upper for keyword in keywords):
                return component
        
        return "OTHER"
    
    def extract_symptom(self, description: str) -> str:
        """Extract symptom keywords from description."""
        if not description:
            return ""
        
        # Common symptom patterns
        symptoms = []
        symptom_patterns = [
            r"(?:slip|slipping|slips)",
            r"(?:stall|stalling|stalls)",
            r"(?:fail|failure|fails|failed)",
            r"(?:leak|leaking|leaks)",
            r"(?:noise|noisy|sounds)",
            r"(?:vibrat|vibration)",
            r"(?:wobbl|wobble)",
            r"(?:shak|shake)",
            r"(?:smoke|smoking)",
            r"(?:overheat|overheating)",
        ]
        
        for pattern in symptom_patterns:
            if re.search(pattern, description, re.IGNORECASE):
                symptoms.append(pattern.replace("(?:", "").replace(")", "").split("|")[0])
        
        return ", ".join(symptoms) if symptoms else ""
    
    def parse_date(self, date_str: str | None) -> datetime | None:
        """Parse date string to datetime."""
        if not date_str or pd.isna(date_str):
            return None
        
        try:
            # Try various date formats
            for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%Y%m%d", "%m-%d-%Y"]:
                try:
                    parsed_date = datetime.strptime(str(date_str), fmt)
                    # Validate: reject dates in the future (more than 1 day ahead to account for timezone)
                    # and dates before 1900 (likely data errors)
                    today = datetime.now()
                    if parsed_date.year < 1900 or parsed_date > today:
                        return None
                    return parsed_date
                except ValueError:
                    continue
            return None
        except Exception:
            return None
    
    def process_complaints(self, data_path: Path, limit: int | None = None) -> list[dict]:
        """Process complaints file (tab-separated .txt format, no header).
        
        Based on NHTSA COMPLAINTS file specification:
        - TAB delimited
        - No header row
        - 49 fields total
        - Dates in YYYYMMDD format
        - Maximum record length: 2824
        """
        print(f"Processing complaints from {data_path}...")
        
        # Field mapping (0-indexed) according to NHTSA specification:
        # 0: CMPLID, 1: ODINO, 2: MFR_NAME, 3: MAKETXT, 4: MODELTXT, 5: YEARTXT,
        # 6: CRASH, 7: FAILDATE, 8: FIRE, 9: INJURED, 10: DEATHS,
        # 11: COMPDESC, 12: CITY, 13: STATE, 14: VIN, 15: DATEA, 16: LDATE,
        # 17: MILES, 18: OCCURENCES, 19: CDESCR, 20: CMPL_TYPE, etc.
        
        chunk_size = 10000
        processed = []
        chunk_num = 0
        
        # Read as tab-separated, no header, use column indices
        # Handle variable column counts and quoted fields
        for chunk in pd.read_csv(
            data_path, 
            chunksize=chunk_size, 
            sep='\t', 
            encoding='latin-1',
            header=None,
            on_bad_lines='skip',  # Skip malformed lines
            engine='python',  # Use Python engine for better error handling
            quoting=3,  # QUOTE_NONE - don't treat quotes specially
            quotechar=None
        ):
            chunk_num += 1
            if chunk_num == 1:
                print(f"  Starting to process chunks (chunk size: {chunk_size:,} rows)...", flush=True)
            if chunk_num % 10 == 0:  # Print progress every 10 chunks (100k records)
                print(f"  Processed {chunk_num * chunk_size:,} rows, {len(processed):,} valid complaints so far...", flush=True)
            for _, row in chunk.iterrows():
                try:
                    # Helper function to safely extract field value
                    def get_field(idx: int, default=None):
                        if len(row) > idx and pd.notna(row.iloc[idx]):
                            val = str(row.iloc[idx]).strip()
                            return val if val else default
                        return default
                    
                    # Extract fields according to specification
                    cmplid = get_field(0, "")  # CMPLID
                    odino = get_field(1, "")  # ODINO
                    mfr_name = get_field(2)  # MFR_NAME
                    make = get_field(3)  # MAKETXT
                    model = get_field(4)  # MODELTXT
                    year_txt = get_field(5)  # YEARTXT
                    
                    # Parse model year (9999 means unknown/N/A)
                    model_year = None
                    if year_txt and year_txt != "9999":
                        try:
                            year_val = int(year_txt)
                            if 1900 <= year_val < 2100:
                                model_year = year_val
                        except (ValueError, TypeError):
                            pass
                    
                    crash_val = get_field(6, "").upper()  # CRASH (Y/N)
                    faildate_str = get_field(7)  # FAILDATE (YYYYMMDD)
                    fire_val = get_field(8, "").upper()  # FIRE (Y/N)
                    
                    # Parse numeric fields
                    injured = 0
                    try:
                        injured_val = get_field(9)
                        if injured_val:
                            injured = int(injured_val)
                    except (ValueError, TypeError):
                        pass
                    
                    deaths = 0
                    try:
                        deaths_val = get_field(10)
                        if deaths_val:
                            deaths = int(deaths_val)
                    except (ValueError, TypeError):
                        pass
                    
                    compdesc = get_field(11, "")  # COMPDESC (component description)
                    city = get_field(12)  # CITY
                    state = get_field(13)  # STATE
                    vin = get_field(14)  # VIN
                    if vin:
                        vin = vin[:17]  # VIN can be 10-17 chars (truncate if longer)
                    
                    datea_str = get_field(15)  # DATEA (date added, YYYYMMDD)
                    ldate_str = get_field(16)  # LDATE (date received, YYYYMMDD)
                    
                    # Parse dates (YYYYMMDD format)
                    date_added = self.parse_date(datea_str)
                    date_received = self.parse_date(ldate_str)
                    fail_date = self.parse_date(faildate_str)
                    
                    # Parse odometer (MILES field 17)
                    odometer_value = None
                    try:
                        miles_val = get_field(17)
                        if miles_val:
                            odometer_value = int(miles_val)
                    except (ValueError, TypeError):
                        pass
                    
                    occurrences = 0
                    try:
                        occ_val = get_field(18)
                        if occ_val:
                            occurrences = int(occ_val)
                    except (ValueError, TypeError):
                        pass
                    
                    cdescr = get_field(19, "")  # CDESCR (complaint description, 2048 chars)
                    cmpl_type = get_field(20)  # CMPL_TYPE (complaint type code)
                    
                    # Additional fields that might be useful
                    police_rpt = get_field(21, "").upper()  # POLICE_RPT_YN
                    purch_dt = get_field(22)  # PURCH_DT
                    orig_owner = get_field(23, "").upper()  # ORIG_OWNER_YN
                    medical_attn = get_field(47, "").upper()  # MEDICAL_ATTN
                    vehicles_towed = get_field(48, "").upper()  # VEHICLES_TOWED_YN
                    
                    # Use CDESCR as primary description, fallback to COMPDESC
                    description = cdescr if cdescr else compdesc
                    
                    complaint = {
                        "nhtsa_id": odino if odino else cmplid,  # Use ODINO as primary, fallback to CMPLID
                        "cmplid": cmplid,  # Store original CMPLID
                        "vin": vin,
                        "make": make,
                        "model": model,
                        "model_year": model_year,
                        "manufacturer": mfr_name,
                        "component": self.extract_component(description, compdesc),
                        "component_desc": compdesc,
                        "symptom": self.extract_symptom(description),
                        "description": description,
                        "complaint_date": fail_date,  # Date of incident
                        "date_received": date_received,  # LDATE
                        "date_added": date_added,  # DATEA
                        "state": state,
                        "city": city,
                        "odometer_value": odometer_value,
                        "odometer_unit": "miles" if odometer_value else None,
                        "occurrences": occurrences,
                        "crashes": 1 if crash_val == "Y" else 0,
                        "fires": 1 if fire_val == "Y" else 0,
                        "injuries": injured,
                        "deaths": deaths,
                        "complaint_type": cmpl_type,
                        "police_reported": 1 if police_rpt == "Y" else 0,
                        "original_owner": 1 if orig_owner == "Y" else 0,
                        "medical_attention": 1 if medical_attn == "Y" else 0,
                        "vehicles_towed": 1 if vehicles_towed == "Y" else 0,
                    }
                    
                    # Only add if we have essential data
                    if complaint["nhtsa_id"] and (complaint["make"] or complaint["vin"]):
                        processed.append(complaint)
                    
                    if limit and len(processed) >= limit:
                        break
                except Exception as e:
                    # Skip malformed rows silently to avoid spam
                    continue
            
            if limit and len(processed) >= limit:
                break
        
        print(f"Processed {len(processed)} complaints")
        self.processed_complaints = processed
        return processed
    
    def process_recalls(self, data_paths: list[Path], limit: int | None = None) -> list[dict]:
        """Process recalls files (TAB-delimited .txt format, no header, 29 fields).
        
        According to NHTSA specification:
        - TAB delimited
        - No header row
        - Dates in YYYYMMDD format
        - 29 fields total
        """
        if not data_paths:
            return []
        
        print(f"Processing recalls from {len(data_paths)} file(s)...")
        
        processed = []
        seen_ids = set()  # Track unique recalls by RECORD_ID or CAMPNO
        chunk_size = 10000
        
        # Field mapping according to NHTSA specification:
        # 0: RECORD_ID, 1: CAMPNO, 2: MAKETXT, 3: MODELTXT, 4: YEARTXT,
        # 5: MFGCAMPNO, 6: COMPNAME, 7: MFGNAME, 8: BGMAN, 9: ENDMAN,
        # 10: RCLTYPECD, 11: POTAFF, 12: ODATE, 13: INFLUENCED_BY, 14: MFGTXT,
        # 15: RCDATE, 16: DATEA, 17: RPNO, 18: FMVSS, 19: DESC_DEFECT,
        # 20: CONEQUENCE_DEFECT, 21: CORRECTIVE_ACTION, 22: NOTES, 23: RCL_CMPT_ID,
        # 24: MFR_COMP_NAME, 25: MFR_COMP_DESC, 26: MFR_COMP_PTNO, 27: DO_NOT_DRIVE, 28: PARK_OUTSIDE
        
        for data_path in data_paths:
            if not data_path.exists():
                print(f"  Warning: {data_path} does not exist, skipping...")
                continue
            
            print(f"  Processing {data_path.name}...")
            chunk_num = 0
            
            try:
                # Read as tab-separated, no header, handle variable column counts
                for chunk in pd.read_csv(
                    data_path,
                    chunksize=chunk_size,
                    sep='\t',
                    encoding='latin-1',
                    header=None,
                    on_bad_lines='skip',
                    engine='python',
                    quoting=3,  # QUOTE_NONE
                    quotechar=None
                ):
                    chunk_num += 1
                    if chunk_num == 1:
                        print(f"    Starting to process chunks (chunk size: {chunk_size:,} rows)...", flush=True)
                    if chunk_num % 10 == 0:
                        print(f"    Processed {chunk_num * chunk_size:,} rows, {len(processed):,} valid recalls so far...", flush=True)
                    
                    for _, row in chunk.iterrows():
                        try:
                            # Extract fields by index (0-based)
                            record_id = str(row.iloc[0]).strip() if len(row) > 0 and pd.notna(row.iloc[0]) else ""
                            campno = str(row.iloc[1]).strip() if len(row) > 1 and pd.notna(row.iloc[1]) else ""
                            maketxt = str(row.iloc[2]).strip() if len(row) > 2 and pd.notna(row.iloc[2]) else None
                            modeltxt = str(row.iloc[3]).strip() if len(row) > 3 and pd.notna(row.iloc[3]) else None
                            yeartxt = str(row.iloc[4]).strip() if len(row) > 4 and pd.notna(row.iloc[4]) else ""
                            
                            # Use CAMPNO as primary identifier, fallback to RECORD_ID
                            nhtsa_id = campno if campno else record_id
                            
                            # Skip if missing essential data
                            if not nhtsa_id or not maketxt:
                                continue
                            
                            # Skip duplicates (same CAMPNO or RECORD_ID)
                            if nhtsa_id in seen_ids:
                                continue
                            seen_ids.add(nhtsa_id)
                            
                            # Parse year - handle special cases like 9999 (unknown)
                            year_start = None
                            year_end = None
                            if yeartxt and yeartxt != "9999":
                                try:
                                    year_val = int(yeartxt)
                                    if 1900 <= year_val < 2100:
                                        year_start = year_val
                                        year_end = year_val
                                except:
                                    pass
                            
                            # Parse manufacturing date range
                            bgman = str(row.iloc[8]).strip() if len(row) > 8 and pd.notna(row.iloc[8]) else ""
                            endman = str(row.iloc[9]).strip() if len(row) > 9 and pd.notna(row.iloc[9]) else ""
                            
                            # Parse dates (YYYYMMDD format)
                            rcdate_str = str(row.iloc[15]).strip() if len(row) > 15 and pd.notna(row.iloc[15]) else ""
                            recall_date = self.parse_date(rcdate_str) if rcdate_str and len(rcdate_str) == 8 else None
                            
                            # Extract component and descriptions
                            compname = str(row.iloc[6]).strip() if len(row) > 6 and pd.notna(row.iloc[6]) else ""
                            desc_defect = str(row.iloc[19]).strip() if len(row) > 19 and pd.notna(row.iloc[19]) else ""
                            consequence = str(row.iloc[20]).strip() if len(row) > 20 and pd.notna(row.iloc[20]) else ""
                            corrective_action = str(row.iloc[21]).strip() if len(row) > 21 and pd.notna(row.iloc[21]) else ""
                            
                            # Extract component from description or component name
                            component = self.extract_component(desc_defect, compname)
                            
                            # Manufacturer campaign number
                            mfgcampno = str(row.iloc[5]).strip() if len(row) > 5 and pd.notna(row.iloc[5]) else ""
                            
                            recall = {
                                "nhtsa_id": nhtsa_id,
                                "recall_number": campno,
                                "recall_date": recall_date,
                                "make": maketxt,
                                "model": modeltxt,
                                "year_start": year_start,
                                "year_end": year_end,
                                "component": component,
                                "defect_description": desc_defect[:5000] if desc_defect else "",  # Truncate to reasonable length
                                "consequence_summary": consequence[:2000] if consequence else "",
                                "remedy_description": corrective_action[:5000] if corrective_action else "",
                                "nhtsa_campaign_number": mfgcampno if mfgcampno else campno,
                            }
                            
                            processed.append(recall)
                            
                            if limit and len(processed) >= limit:
                                break
                        except Exception as e:
                            # Skip malformed rows
                            continue
                    
                    if limit and len(processed) >= limit:
                        break
                        
            except Exception as e:
                print(f"  Error reading recalls file {data_path}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"Processed {len(processed)} unique recalls")
        self.processed_recalls = processed
        return processed
