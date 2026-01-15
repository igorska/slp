"""Feature tests for VIN lookup (Intake Coordinator use case).

As an intake coordinator, I want to enter a client's VIN and immediately see 
if there are known defects for that vehicle, so I can quickly determine if 
the case is worth pursuing.
"""


class TestVINLookup:
    """Test VIN lookup functionality."""
    
    def test_vin_lookup_with_known_defects(self, test_client, sample_vehicle, sample_complaints, sample_recalls):
        """Test VIN lookup when vehicle has known defects and recalls."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Look up defects for VIN 1HGCV1F30MA123456",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "response" in data
        assert "conversation_id" in data
        assert "messages" in data
        
        # Verify response contains VIN information
        response_text = data["response"].lower()
        assert "1hgcv1f30ma123456" in response_text.lower() or "vin" in response_text
        
        # Verify response mentions defects/complaints
        assert any(keyword in response_text for keyword in [
            "complaint", "defect", "issue", "problem", "transmission", "honda", "accord"
        ])
    
    def test_vin_lookup_with_recalls(self, test_client, sample_vehicle, sample_complaints, sample_recalls):
        """Test VIN lookup includes recall information."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "What defects are known for VIN 1HGCV1F30MA123456?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention recalls
        assert any(keyword in response_text for keyword in [
            "recall", "21v-001", "transmission"
        ])
    
    def test_vin_lookup_severity_indicators(self, test_client, sample_vehicle, sample_complaints):
        """Test VIN lookup shows severity indicators (crashes, fires, injuries)."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Check VIN 1HGCV1F30MA123456 for recalls and defects",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention severity if present
        # One complaint has crashes=1
        assert "crash" in response_text or "accident" in response_text or "severity" in response_text
    
    def test_vin_lookup_component_breakdown(self, test_client, sample_vehicle, sample_complaints):
        """Test VIN lookup provides component breakdown."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me all defects for VIN 1HGCV1F30MA123456",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention components
        assert any(keyword in response_text for keyword in [
            "transmission", "engine", "component"
        ])
    
    def test_vin_lookup_vehicle_info(self, test_client, sample_vehicle):
        """Test VIN lookup returns vehicle information."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Look up VIN 1HGCV1F30MA123456",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention vehicle details
        assert any(keyword in response_text for keyword in [
            "honda", "accord", "2021"
        ])
    
    def test_vin_lookup_no_defects(self, test_client, db_session):
        """Test VIN lookup when vehicle has no known defects."""
        # Create a vehicle with no complaints
        from database.models import Vehicle
        vehicle = Vehicle(
            vin="1HGCM82633A123456",
            make="HONDA",
            model="CIVIC",
            year=2022,
        )
        db_session.add(vehicle)
        db_session.commit()
        
        response = test_client.post(
            "/api/query",
            json={
                "query": "Check VIN 1HGCM82633A123456 for defects",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should indicate no defects found or very few
        assert any(keyword in response_text for keyword in [
            "no", "none", "0", "not found", "no complaints", "no defects"
        ])
    
    def test_vin_lookup_invalid_format(self, test_client):
        """Test VIN lookup with invalid VIN format."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Look up VIN INVALID123",
                "conversation_id": None
            }
        )
        
        # Should still return 200 (agent handles gracefully)
        assert response.status_code == 200
        data = response.json()
        # Agent should provide helpful response about invalid VIN
    
    def test_vin_lookup_multiple_complaints(self, test_client, sample_vehicle, sample_complaints):
        """Test VIN lookup aggregates multiple complaints correctly."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "How many complaints are there for VIN 1HGCV1F30MA123456?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention complaint count (we have 3 complaints for this VIN)
        assert any(keyword in response_text for keyword in [
            "3", "three", "multiple", "several", "complaints"
        ])
    
    def test_vin_lookup_recent_complaints(self, test_client, sample_vehicle, sample_complaints):
        """Test VIN lookup shows recent complaints."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me recent complaints for VIN 1HGCV1F30MA123456",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention recent complaints or dates
        assert any(keyword in response_text for keyword in [
            "recent", "2023", "date", "complaint"
        ])
    
    def test_vin_lookup_case_worth_pursuing(self, test_client, sample_vehicle, sample_complaints, sample_recalls):
        """Test VIN lookup helps determine if case is worth pursuing."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Is VIN 1HGCV1F30MA123456 worth pursuing? Show me defects and recalls",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should provide information to assess case viability
        assert any(keyword in response_text for keyword in [
            "complaint", "recall", "defect", "issue", "case", "strength"
        ])
    
    def test_vin_lookup_partial_vin_11_chars(self, test_client, db_session):
        """Test VIN lookup with 11-character partial VIN."""
        from database.models import Complaint, Vehicle
        
        # Create multiple vehicles with VINs that share the same 11-character prefix
        base_vin = "1HGCV1F30MA"
        vin1 = base_vin + "123456"  # 17 chars
        vin2 = base_vin + "789012"  # 17 chars
        vin3 = base_vin + "345678"  # 17 chars
        
        # Create vehicles
        vehicle1 = Vehicle(vin=vin1, make="HONDA", model="ACCORD", year=2021)
        vehicle2 = Vehicle(vin=vin2, make="HONDA", model="ACCORD", year=2021)
        vehicle3 = Vehicle(vin=vin3, make="HONDA", model="CIVIC", year=2020)
        db_session.add_all([vehicle1, vehicle2, vehicle3])
        db_session.commit()
        
        # Create complaints for these VINs
        complaint1 = Complaint(
            nhtsa_id="CMP001", vin=vin1, vehicle_id=vehicle1.id,
            make="HONDA", model="ACCORD", model_year=2021,
            component="TRANSMISSION", description="Transmission slipping"
        )
        complaint2 = Complaint(
            nhtsa_id="CMP002", vin=vin2, vehicle_id=vehicle2.id,
            make="HONDA", model="ACCORD", model_year=2021,
            component="ENGINE", description="Engine stalling"
        )
        complaint3 = Complaint(
            nhtsa_id="CMP003", vin=vin3, vehicle_id=vehicle3.id,
            make="HONDA", model="CIVIC", model_year=2020,
            component="BRAKES", description="Brake failure"
        )
        db_session.add_all([complaint1, complaint2, complaint3])
        db_session.commit()
        
        # Test with 11-character partial VIN
        response = test_client.post(
            "/api/query",
            json={
                "query": f"Look up defects for VIN {base_vin}",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention multiple matches or ask for more information
        # OR if it finds a single match, should show results
        assert any(keyword in response_text for keyword in [
            "multiple", "matches", "select", "found", "vehicles", 
            "complaint", "defect", "honda", "accord", "civic"
        ])
    
    def test_vin_lookup_partial_vin_single_match(self, test_client, db_session):
        """Test VIN lookup with 11-character partial VIN that matches only one vehicle."""
        from database.models import Complaint, Vehicle
        
        # Create a single vehicle with a unique 11-character prefix
        base_vin = "1FAPP6045NH"
        full_vin = base_vin + "123456"  # 17 chars
        
        vehicle = Vehicle(vin=full_vin, make="FORD", model="F-150", year=2020)
        db_session.add(vehicle)
        db_session.commit()
        
        complaint = Complaint(
            nhtsa_id="CMP004", vin=full_vin, vehicle_id=vehicle.id,
            make="FORD", model="F-150", model_year=2020,
            component="TRANSMISSION", description="Transmission issues"
        )
        db_session.add(complaint)
        db_session.commit()
        
        # Test with 11-character partial VIN
        response = test_client.post(
            "/api/query",
            json={
                "query": f"Check VIN {base_vin} for defects",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should find the single match and show results
        assert any(keyword in response_text for keyword in [
            "ford", "f-150", "2020", "complaint", "defect", "transmission"
        ])
