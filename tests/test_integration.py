"""Integration tests covering additional edge cases and workflows."""


class TestIntegration:
    """Integration tests for additional scenarios."""
    
    def test_comprehensive_case_analysis(self, test_client, sample_vehicle, sample_complaints, sample_recalls):
        """Test comprehensive case analysis pattern from user guide."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "My 2021 Honda Accord keeps having transmission problems",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should provide comprehensive analysis
        assert any(keyword in response_text for keyword in [
            "honda", "accord", "2021", "transmission", "complaint", "recall"
        ])
    
    def test_follow_up_questions(self, test_client, sample_complaints):
        """Test follow-up questions maintain context."""
        # First query
        response1 = test_client.post(
            "/api/query",
            json={
                "query": "My 2021 Honda Accord has transmission problems",
                "conversation_id": None
            }
        )
        
        assert response1.status_code == 200
        data1 = response1.json()
        conversation_id = data1["conversation_id"]
        
        # Follow-up
        response2 = test_client.post(
            "/api/query",
            json={
                "query": "What about 2020 models?",
                "conversation_id": conversation_id
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        response_text = data2["response"].lower()
        
        # Should maintain context about Honda Accord
        assert any(keyword in response_text for keyword in [
            "honda", "accord", "2020", "transmission"
        ])
    
    def test_case_strength_assessment(self, test_client, sample_complaints, sample_recalls):
        """Test case strength assessment."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "What's the case strength for 2021 Honda Accord transmission problems?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should assess case strength
        assert any(keyword in response_text for keyword in [
            "case", "strength", "score", "complaint", "recall", "severity"
        ])
    
    def test_multi_vehicle_comparison(self, test_client, sample_complaints):
        """Test comparing multiple vehicles."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Compare transmission problems between 2021 Honda Accord and 2021 Tesla Model 3",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should compare vehicles
        assert any(keyword in response_text for keyword in [
            "honda", "tesla", "compare", "transmission"
        ])
    
    def test_component_specific_analysis(self, test_client, sample_complaints):
        """Test component-specific analysis across models."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Analyze transmission problems across all 2021 Honda models",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        # Should analyze component across models
        assert "response" in data
    
    def test_year_range_analysis(self, test_client, sample_complaints):
        """Test analyzing defects across model years."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Compare transmission problems in 2019, 2020, and 2021 Honda Accord",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should compare years
        assert any(keyword in response_text for keyword in [
            "2019", "2020", "2021", "compare", "honda", "accord"
        ])
    
    def test_combined_filters(self, test_client, sample_complaints):
        """Test queries with combined filters."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find transmission slipping complaints in 2021 Honda Accord with crashes",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should apply all filters
        assert any(keyword in response_text for keyword in [
            "transmission", "honda", "accord", "2021", "crash"
        ])
    
    def test_specific_information_request(self, test_client, sample_complaints, sample_recalls):
        """Test requesting specific information."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Just show me the recall status for 2021 Honda Accord transmission",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should focus on recall information
        assert any(keyword in response_text for keyword in [
            "recall", "honda", "accord", "transmission"
        ])
    
    def test_health_check(self, test_client):
        """Test health check endpoint."""
        response = test_client.get("/api/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_empty_query(self, test_client):
        """Test handling of empty query."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "",
                "conversation_id": None
            }
        )
        
        # Should handle gracefully (may return 200 with error message or 422)
        assert response.status_code in [200, 422]
    
    def test_very_long_query(self, test_client):
        """Test handling of very long query."""
        long_query = "Find " + "transmission " * 100 + "problems"
        response = test_client.post(
            "/api/query",
            json={
                "query": long_query,
                "conversation_id": None
            }
        )
        
        # Should handle gracefully
        assert response.status_code == 200
    
    def test_special_characters_in_query(self, test_client):
        """Test handling of special characters."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Find complaints about 'transmission' & \"brake\" issues (2021)",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
    
    def test_conversation_context_persistence(self, test_client, sample_complaints):
        """Test conversation context persists across multiple queries."""
        # Query 1
        response1 = test_client.post(
            "/api/query",
            json={
                "query": "My 2021 Honda Accord has transmission problems",
                "conversation_id": None
            }
        )
        data1 = response1.json()
        conversation_id = data1["conversation_id"]
        
        # Query 2 - should remember context
        response2 = test_client.post(
            "/api/query",
            json={
                "query": "Show me the geographic distribution",
                "conversation_id": conversation_id
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        response_text = data2["response"].lower()
        
        # Should maintain context about Honda Accord transmission
        assert any(keyword in response_text for keyword in [
            "geographic", "distribution", "honda", "accord", "transmission"
        ])
        
        # Query 3 - should still remember
        response3 = test_client.post(
            "/api/query",
            json={
                "query": "What about the trend?",
                "conversation_id": conversation_id
            }
        )
        
        assert response3.status_code == 200
        data3 = response3.json()
        response_text3 = data3["response"].lower()
        
        # Should still maintain context
        assert any(keyword in response_text3 for keyword in [
            "trend", "honda", "accord", "transmission"
        ])
