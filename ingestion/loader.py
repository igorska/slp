"""Load processed data into PostgreSQL database."""
from sqlalchemy.orm import Session
from database.models import Vehicle, Complaint, Recall, ComplaintComponent
from database.connection import SessionLocal
from tqdm import tqdm


class NHTSALoader:
    """Loads processed NHTSA data into database."""
    
    def __init__(self, db: Session = None):
        self.db = db or SessionLocal()
        self.component_cache = {}
    
    def get_or_create_component(self, component_name: str) -> int:
        """Get or create complaint component."""
        # Truncate component name to 200 chars to match database column
        component_name = component_name[:200] if component_name else ""
        if not component_name:
            return None
        
        if component_name in self.component_cache:
            return self.component_cache[component_name]
        
        component = self.db.query(ComplaintComponent).filter_by(name=component_name).first()
        if not component:
            component = ComplaintComponent(name=component_name)
            self.db.add(component)
            self.db.flush()
        
        self.component_cache[component_name] = component.id
        return component.id
    
    def load_vehicles(self, complaints: list[dict]) -> dict[str, int]:
        """Load vehicles from complaints data."""
        print("Loading vehicles...")
        vin_to_id = {}
        vehicles_to_create = {}
        
        for complaint in tqdm(complaints, desc="Processing vehicles"):
            vin = complaint.get("vin")
            if not vin or len(vin) < 10:  # Skip invalid VINs (accept 10-17 chars)
                continue
            
            if vin in vin_to_id:
                continue
            
            # Check if vehicle exists
            vehicle = self.db.query(Vehicle).filter_by(vin=vin).first()
            if vehicle:
                vin_to_id[vin] = vehicle.id
                continue
            
            # Prepare vehicle data
            if vin not in vehicles_to_create:
                vehicles_to_create[vin] = {
                    "vin": vin,
                    "make": complaint.get("make"),
                    "model": complaint.get("model"),
                    "year": complaint.get("model_year"),
                }
        
        # Bulk insert vehicles
        if vehicles_to_create:
            for vin, vehicle_data in tqdm(vehicles_to_create.items(), desc="Inserting vehicles"):
                vehicle = Vehicle(**vehicle_data)
                self.db.add(vehicle)
            
            self.db.commit()
            
            # Fetch IDs
            for vin in vehicles_to_create.keys():
                vehicle = self.db.query(Vehicle).filter_by(vin=vin).first()
                if vehicle:
                    vin_to_id[vin] = vehicle.id
        
        print(f"Loaded {len(vin_to_id)} vehicles")
        return vin_to_id
    
    def load_complaints(self, complaints: list[dict], vin_to_id: dict[str, int]):
        """Load complaints into database."""
        print("Loading complaints...")
        
        existing_ids = {row[0] for row in self.db.query(Complaint.nhtsa_id).all() if row[0]}
        
        complaints_to_insert = []
        seen_ids = set()
        for complaint in tqdm(complaints, desc="Processing complaints"):
            nhtsa_id = complaint.get("nhtsa_id")
            if not nhtsa_id or nhtsa_id in existing_ids or nhtsa_id in seen_ids:
                continue
            seen_ids.add(nhtsa_id)
            
            vin = complaint.get("vin")
            vehicle_id = vin_to_id.get(vin) if vin else None
            
            component_id = None
            component_name = complaint.get("component")
            if component_name:
                component_id = self.get_or_create_component(component_name)
            
            complaint_obj = Complaint(
                nhtsa_id=nhtsa_id,
                vehicle_id=vehicle_id,
                vin=vin,
                make=complaint.get("make"),
                model=complaint.get("model"),
                model_year=complaint.get("model_year"),
                component=component_name,
                component_id=component_id,
                symptom=complaint.get("symptom"),
                description=complaint.get("description"),
                complaint_date=complaint.get("complaint_date"),
                date_received=complaint.get("date_received"),
                state=complaint.get("state"),
                city=complaint.get("city"),
                odometer_value=complaint.get("odometer_value"),
                odometer_unit=complaint.get("odometer_unit"),
                crashes=complaint.get("crashes", 0),
                fires=complaint.get("fires", 0),
                injuries=complaint.get("injuries", 0),
                deaths=complaint.get("deaths", 0),
            )
            complaints_to_insert.append(complaint_obj)
            
            # Batch insert every 1000 records
            if len(complaints_to_insert) >= 1000:
                self.db.bulk_save_objects(complaints_to_insert)
                self.db.commit()
                complaints_to_insert = []
        
        # Insert remaining
        if complaints_to_insert:
            self.db.bulk_save_objects(complaints_to_insert)
            self.db.commit()
        
        print(f"Loaded {len(complaints_to_insert)} new complaints")
    
    def load_recalls(self, recalls: list[dict]):
        """Load recalls into database."""
        print("Loading recalls...")
        
        existing_ids = {row[0] for row in self.db.query(Recall.nhtsa_id).all()}
        
        recalls_to_insert = []
        for recall in tqdm(recalls, desc="Processing recalls"):
            nhtsa_id = recall.get("nhtsa_id")
            if not nhtsa_id or nhtsa_id in existing_ids:
                continue
            
            recall_obj = Recall(
                nhtsa_id=nhtsa_id,
                recall_number=recall.get("recall_number"),
                recall_date=recall.get("recall_date"),
                make=recall.get("make"),
                model=recall.get("model"),
                year_start=recall.get("year_start"),
                year_end=recall.get("year_end"),
                component=recall.get("component"),
                defect_description=recall.get("defect_description"),
                consequence_summary=recall.get("consequence_summary"),
                remedy_description=recall.get("remedy_description"),
                nhtsa_campaign_number=recall.get("nhtsa_campaign_number"),
            )
            recalls_to_insert.append(recall_obj)
            
            if len(recalls_to_insert) >= 1000:
                self.db.bulk_save_objects(recalls_to_insert)
                self.db.commit()
                recalls_to_insert = []
        
        if recalls_to_insert:
            self.db.bulk_save_objects(recalls_to_insert)
            self.db.commit()
        
        print(f"Loaded {len(recalls_to_insert)} new recalls")
    
    def load_all(self, complaints: list[dict], recalls: list[dict]):
        """Load all data into database."""
        vin_to_id = self.load_vehicles(complaints)
        self.load_complaints(complaints, vin_to_id)
        self.load_recalls(recalls)
        print("Data loading complete!")
