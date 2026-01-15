"""Feature tests for symptom-based search (Case Attorney use case).

As a case attorney, I want to search complaints by symptom (e.g., "transmission
slipping", "engine stalling at highway speeds") to find similar cases that 
support my client's claim.
"""


class TestSymptomSearch:
    """Test symptom-based complaint search functionality."""
    
    def test_search_by_symptom_transmission_slipping(self, test_client, sample_complaints):
        """Test searching for transmission slipping complaints."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find complaints about transmission slipping in Honda vehicles",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should find transmission slipping complaints
        assert any(keyword in response_text for keyword in [
            "transmission", "slipping", "honda", "accord", "complaint"
        ])
    
    def test_search_by_symptom_engine_stalling(self, test_client, sample_complaints):
        """Test searching for engine stalling complaints."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Search for complaints about engine stalling at highway speeds",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should find engine stalling complaints
        assert any(keyword in response_text for keyword in [
            "engine", "stalling", "highway", "complaint"
        ])
    
    def test_search_by_symptom_with_make_model_filter(self, test_client, sample_complaints):
        """Test symptom search with make and model filters."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find transmission problems in 2021 Honda Accord",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should find filtered results
        assert any(keyword in response_text for keyword in [
            "transmission", "honda", "accord", "2021"
        ])
    
    def test_search_by_symptom_brake_failure(self, test_client, sample_complaints):
        """Test searching for brake failure complaints."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Search for brake failure complaints in 2020 Ford F-150",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should find brake failure complaints
        assert any(keyword in response_text for keyword in [
            "brake", "failure", "ford", "f-150", "2020"
        ])
    
    def test_search_by_symptom_severity_indicators(self, test_client, sample_complaints):
        """Test symptom search includes severity indicators."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find brake failure complaints with crashes or injuries",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention severity
        assert any(keyword in response_text for keyword in [
            "crash", "injury", "severity", "accident"
        ])
    
    def test_search_by_symptom_component_frequency(self, test_client, sample_complaints):
        """Test symptom search provides component frequency breakdown."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find complaints about transmission slipping in Honda Accord",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention component information
        assert any(keyword in response_text for keyword in [
            "transmission", "component", "frequency"
        ])
    
    def test_search_by_symptom_location_info(self, test_client, sample_complaints):
        """Test symptom search includes location information."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me complaints about transmission slipping with locations",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention locations
        assert any(keyword in response_text for keyword in [
            "california", "texas", "ca", "tx", "location", "state", "city"
        ])
    
    def test_search_by_symptom_no_results(self, test_client, db_session):
        """Test symptom search when no results found."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find complaints about alien abduction in vehicles",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should indicate no results
        assert any(keyword in response_text for keyword in [
            "no", "not found", "0", "none", "no complaints"
        ])
    
    def test_search_by_symptom_multiple_keywords(self, test_client, sample_complaints):
        """Test symptom search with multiple descriptive keywords."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find complaints about sudden acceleration and loss of control",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        # Should handle multiple keywords gracefully
        data = response.json()
        assert "response" in data
    
    def test_search_by_symptom_similar_cases(self, test_client, sample_complaints):
        """Test symptom search finds similar cases to support client claim."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find similar cases to transmission slipping in 2021 Honda Accord",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should find similar cases
        assert any(keyword in response_text for keyword in [
            "similar", "case", "complaint", "transmission", "honda", "accord"
        ])
    
    def test_search_by_symptom_with_year_filter(self, test_client, sample_complaints):
        """Test symptom search with year filter."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me engine problems in 2019 Toyota Camry",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        # Should handle year filter
        assert "response" in data
    
    def test_search_by_symptom_case_attorney_workflow(self, test_client, sample_complaints):
        """Test complete workflow for case attorney finding supporting cases."""
        # First query
        response1 = test_client.post(
            "/api/query",
            json={
                "query": "Find complaints about transmission slipping in Honda vehicles",
                "conversation_id": None
            }
        )
        
        assert response1.status_code == 200
        data1 = response1.json()
        conversation_id = data1["conversation_id"]
        
        # Follow-up query
        response2 = test_client.post(
            "/api/query",
            json={
                "query": "What about 2021 models specifically?",
                "conversation_id": conversation_id
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        response_text = data2["response"].lower()
        
        # Should maintain context and filter by year
        assert any(keyword in response_text for keyword in [
            "2021", "honda", "transmission"
        ])
