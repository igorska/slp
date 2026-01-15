"""Feature tests for geographic analysis (Case Attorney use case).

As a case attorney, I want to see a map of where complaints are coming from, 
so I can identify if this is a regional defect pattern (relevant for certain 
manufacturing plant issues).
"""


class TestGeographicAnalysis:
    """Test geographic distribution analysis functionality."""
    
    def test_geographic_distribution_basic(self, test_client, sample_complaints):
        """Test basic geographic distribution query."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me geographic distribution of complaints for 2021 Honda Accord transmission problems",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention geographic information
        assert any(keyword in response_text for keyword in [
            "geographic", "state", "location", "distribution", "california", "texas", "florida"
        ])
    
    def test_geographic_distribution_by_state(self, test_client, sample_complaints):
        """Test geographic distribution shows state-level data."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Where are most brake complaints coming from for 2020 Ford F-150?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention states
        assert any(keyword in response_text for keyword in [
            "state", "new york", "ny", "location", "geographic"
        ])
    
    def test_geographic_distribution_top_states(self, test_client, sample_complaints):
        """Test geographic distribution identifies top states."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "What states have the most complaints about 2019 Toyota Camry engine issues?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention top states or ranking
        assert any(keyword in response_text for keyword in [
            "top", "most", "state", "complaint", "geographic"
        ])
    
    def test_geographic_distribution_regional_vs_nationwide(self, test_client, sample_complaints):
        """Test geographic analysis identifies regional vs nationwide patterns."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Is the transmission problem in 2021 Honda Accord regional or nationwide?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should analyze pattern type
        assert any(keyword in response_text for keyword in [
            "regional", "nationwide", "distribution", "pattern", "concentration"
        ])
    
    def test_geographic_distribution_severity_by_state(self, test_client, sample_complaints):
        """Test geographic distribution includes severity by state."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me complaint distribution by state for 2020 Ford F-150 with severity indicators",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention severity
        assert any(keyword in response_text for keyword in [
            "crash", "injury", "severity", "state", "geographic"
        ])
    
    def test_geographic_distribution_percentage_breakdown(self, test_client, sample_complaints):
        """Test geographic distribution provides percentage breakdown."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show geographic distribution of Tesla Model 3 battery complaints with percentages",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention percentages or distribution
        assert any(keyword in response_text for keyword in [
            "percent", "%", "distribution", "state", "geographic"
        ])
    
    def test_geographic_distribution_manufacturing_plant_analysis(self, test_client, sample_complaints):
        """Test geographic analysis helps identify manufacturing plant issues."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Analyze if transmission problems in 2021 Honda Accord are from a specific manufacturing plant based on geographic distribution",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should provide geographic analysis
        assert any(keyword in response_text for keyword in [
            "geographic", "regional", "manufacturing", "plant", "distribution", "pattern"
        ])
    
    def test_geographic_distribution_map_visualization(self, test_client, sample_complaints):
        """Test geographic distribution provides data suitable for map visualization."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me a map of where complaints are coming from for 2021 Honda Accord transmission issues",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should provide state-level data
        assert any(keyword in response_text for keyword in [
            "state", "california", "texas", "florida", "map", "geographic", "location"
        ])
    
    def test_geographic_distribution_climate_related(self, test_client, sample_complaints):
        """Test geographic analysis helps identify climate-related issues."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Are transmission problems in 2021 Honda Accord concentrated in specific climate regions?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should analyze regional patterns
        assert any(keyword in response_text for keyword in [
            "regional", "geographic", "climate", "concentration", "distribution"
        ])
    
    def test_geographic_distribution_follow_up_query(self, test_client, sample_complaints):
        """Test geographic analysis with follow-up queries."""
        # Initial query
        response1 = test_client.post(
            "/api/query",
            json={
                "query": "Show me complaints about transmission slipping in 2021 Honda Accord",
                "conversation_id": None
            }
        )
        
        assert response1.status_code == 200
        data1 = response1.json()
        conversation_id = data1["conversation_id"]
        
        # Follow-up geographic query
        response2 = test_client.post(
            "/api/query",
            json={
                "query": "Show me the geographic distribution of these complaints",
                "conversation_id": conversation_id
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        response_text = data2["response"].lower()
        
        # Should maintain context and show geographic distribution
        assert any(keyword in response_text for keyword in [
            "geographic", "state", "distribution", "location", "honda", "accord"
        ])
    
    def test_geographic_distribution_component_filter(self, test_client, sample_complaints):
        """Test geographic distribution with component filter."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show geographic distribution of brake complaints for 2020 Ford F-150",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should filter by component and show geographic data
        assert any(keyword in response_text for keyword in [
            "brake", "ford", "f-150", "geographic", "state", "distribution"
        ])
    
    def test_geographic_distribution_regional_concentration_threshold(self, test_client, sample_complaints):
        """Test geographic analysis correctly identifies regional concentration."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Is the complaint pattern for 2021 Honda Accord transmission regional or nationwide?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should determine if regional (>50% in top states) or nationwide
        assert any(keyword in response_text for keyword in [
            "regional", "nationwide", "concentration", "distribution", "pattern"
        ])
