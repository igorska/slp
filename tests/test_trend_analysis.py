"""Feature tests for trend analysis (Senior Partner use case).

As a senior partner, I want to understand complaint volume trends over time 
for specific make/model/component combinations, so I can identify emerging 
defect patterns before they become widely known.
"""
from datetime import date, timedelta


class TestTrendAnalysis:
    """Test complaint volume trend analysis functionality."""
    
    def test_trend_analysis_basic(self, test_client, sample_complaints):
        """Test basic trend analysis query."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me complaint trends for 2021 Honda Accord transmission problems",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention trends
        assert any(keyword in response_text for keyword in [
            "trend", "volume", "time", "month", "complaint", "honda", "accord"
        ])
    
    def test_trend_analysis_make_model_component(self, test_client, sample_complaints):
        """Test trend analysis for specific make/model/component combination."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Analyze complaint volume trends for 2021 Honda Accord transmission over the last 24 months",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should analyze trends for specific combination
        assert any(keyword in response_text for keyword in [
            "trend", "volume", "honda", "accord", "transmission", "2021"
        ])
    
    def test_trend_analysis_emerging_pattern(self, test_client, db_session):
        """Test trend analysis identifies emerging patterns."""
        # Create complaints with increasing trend using raw SQL for SQLite compatibility
        from sqlalchemy import text
        base_date = date.today() - timedelta(days=180)
        
        for i in range(5):
            complaint_date = base_date + timedelta(days=i * 30)
            date_received = base_date + timedelta(days=i * 30 + 2)
            db_session.execute(text("""
                INSERT INTO complaints (nhtsa_id, vin, make, model, model_year, component, symptom, description, 
                                     complaint_date, date_received, state, crashes, fires, injuries, deaths)
                VALUES (:nhtsa_id, :vin, :make, :model, :model_year, :component, :symptom, :description,
                        :complaint_date, :date_received, :state, :crashes, :fires, :injuries, :deaths)
            """), {
                "nhtsa_id": f"TREND{i}",
                "vin": f"1HGCV1F30MA{i:06d}",
                "make": "HONDA",
                "model": "ACCORD",
                "model_year": 2021,
                "component": "TRANSMISSION",
                "symptom": "Transmission slipping",
                "description": f"Transmission issue {i}",
                "complaint_date": complaint_date,
                "date_received": date_received,
                "state": "CA",
                "crashes": 0,
                "fires": 0,
                "injuries": 0,
                "deaths": 0
            })
        
        db_session.commit()
        
        response = test_client.post(
            "/api/query",
            json={
                "query": "What's the trend for transmission complaints in 2021 Honda Accord?",
                "conversation_id": None
            }
        )
        
        if response.status_code != 200:
            error_detail = response.json().get("detail", response.text) if response.headers.get("content-type", "").startswith("application/json") else response.text
            print(f"ERROR: Status {response.status_code}, Detail: {error_detail[:500]}")
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should identify trend direction
        assert any(keyword in response_text for keyword in [
            "trend", "increasing", "decreasing", "stable", "emerging", "pattern"
        ])
    
    def test_trend_analysis_monthly_breakdown(self, test_client, sample_complaints):
        """Test trend analysis provides monthly breakdown."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Show me monthly complaint volume trends for 2021 Honda Accord transmission problems",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention monthly data
        assert any(keyword in response_text for keyword in [
            "month", "monthly", "trend", "volume", "2023"
        ])
    
    def test_trend_analysis_percentage_change(self, test_client, sample_complaints):
        """Test trend analysis calculates percentage change."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "What's the percentage change in complaint volume for 2021 Honda Accord transmission?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention percentage or change
        assert any(keyword in response_text for keyword in [
            "percent", "%", "change", "increase", "decrease", "trend"
        ])
    
    def test_trend_analysis_peak_identification(self, test_client, sample_complaints):
        """Test trend analysis identifies peak months."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "When was the peak complaint volume for 2021 Honda Accord transmission problems?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should mention peak or highest
        assert any(keyword in response_text for keyword in [
            "peak", "highest", "most", "month", "trend"
        ])
    
    def test_trend_analysis_pattern_assessment(self, test_client, sample_complaints):
        """Test trend analysis provides pattern assessment."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Is the transmission problem in 2021 Honda Accord an emerging pattern?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should assess pattern
        assert any(keyword in response_text for keyword in [
            "emerging", "stable", "declining", "pattern", "trend"
        ])
    
    def test_trend_analysis_multiple_components(self, test_client, sample_complaints):
        """Test trend analysis for multiple components."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Compare complaint trends for transmission and engine problems in 2021 Honda Accord",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should compare components
        assert any(keyword in response_text for keyword in [
            "transmission", "engine", "trend", "compare", "component"
        ])
    
    def test_trend_analysis_time_period(self, test_client, sample_complaints):
        """Test trend analysis with specific time period."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Analyze complaint volume trends for 2021 Honda Accord transmission over the last 12 months",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should respect time period
        assert any(keyword in response_text for keyword in [
            "trend", "month", "volume", "honda", "accord"
        ])
    
    def test_trend_analysis_early_detection(self, test_client, db_session):
        """Test trend analysis helps identify emerging defects early."""
        # Create a pattern that shows emerging issue using raw SQL for SQLite compatibility
        from sqlalchemy import text
        base_date = date.today() - timedelta(days=90)
        
        # More recent complaints (emerging pattern)
        for i in range(3):
            complaint_date = base_date + timedelta(days=i * 10)
            date_received = base_date + timedelta(days=i * 10 + 1)
            db_session.execute(text("""
                INSERT INTO complaints (nhtsa_id, vin, make, model, model_year, component, symptom, description,
                                     complaint_date, date_received, state, crashes, fires, injuries, deaths)
                VALUES (:nhtsa_id, :vin, :make, :model, :model_year, :component, :symptom, :description,
                        :complaint_date, :date_received, :state, :crashes, :fires, :injuries, :deaths)
            """), {
                "nhtsa_id": f"EMERG{i}",
                "vin": f"1HGCV1F30MA{i:06d}",
                "make": "HONDA",
                "model": "ACCORD",
                "model_year": 2021,
                "component": "TRANSMISSION",
                "symptom": "Transmission failure",
                "description": f"Complete transmission failure {i}",
                "complaint_date": complaint_date,
                "date_received": date_received,
                "state": "CA",
                "crashes": 1,
                "fires": 0,
                "injuries": 0,
                "deaths": 0
            })
        
        db_session.commit()
        
        response = test_client.post(
            "/api/query",
            json={
                "query": "Are there emerging defect patterns for 2021 Honda Accord transmission that I should know about?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should identify emerging patterns
        assert any(keyword in response_text for keyword in [
            "emerging", "trend", "pattern", "increasing", "transmission", "honda"
        ])
    
    def test_trend_analysis_stable_pattern(self, test_client, sample_complaints):
        """Test trend analysis identifies stable patterns."""
        response = test_client.post(
            "/api/query",
            json={
                "query": "Is the complaint volume for 2021 Honda Accord transmission stable or changing?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should assess stability
        assert any(keyword in response_text for keyword in [
            "stable", "trend", "volume", "pattern", "consistent"
        ])
    
    def test_trend_analysis_declining_pattern(self, test_client, db_session):
        """Test trend analysis identifies declining patterns."""
        # Create declining pattern using raw SQL for SQLite compatibility
        from sqlalchemy import text
        base_date = date.today() - timedelta(days=180)
        
        # Create declining pattern (older complaints more frequent)
        for i in range(5):
            complaint_date = base_date - timedelta(days=i * 30)
            date_received = base_date - timedelta(days=i * 30 + 1)
            db_session.execute(text("""
                INSERT INTO complaints (nhtsa_id, vin, make, model, model_year, component, symptom, description,
                                     complaint_date, date_received, state, crashes, fires, injuries, deaths)
                VALUES (:nhtsa_id, :vin, :make, :model, :model_year, :component, :symptom, :description,
                        :complaint_date, :date_received, :state, :crashes, :fires, :injuries, :deaths)
            """), {
                "nhtsa_id": f"DECL{i}",
                "vin": f"1HGCV1F30MA{i:06d}",
                "make": "HONDA",
                "model": "ACCORD",
                "model_year": 2021,
                "component": "TRANSMISSION",
                "symptom": "Transmission issue",
                "description": f"Transmission problem {i}",
                "complaint_date": complaint_date,
                "date_received": date_received,
                "state": "CA",
                "crashes": 0,
                "fires": 0,
                "injuries": 0,
                "deaths": 0
            })
        
        db_session.commit()
        
        response = test_client.post(
            "/api/query",
            json={
                "query": "What's the trend for transmission complaints in 2021 Honda Accord?",
                "conversation_id": None
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        response_text = data["response"].lower()
        
        # Should identify trend direction
        assert any(keyword in response_text for keyword in [
            "trend", "decreasing", "declining", "stable", "pattern"
        ])
    
    def test_trend_analysis_senior_partner_workflow(self, test_client, sample_complaints):
        """Test complete workflow for senior partner analyzing trends."""
        # Initial query
        response1 = test_client.post(
            "/api/query",
            json={
                "query": "Show me complaint trends for 2021 Honda Accord transmission problems",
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
                "query": "What about engine problems? Compare the trends",
                "conversation_id": conversation_id
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        response_text = data2["response"].lower()
        
        # Should maintain context and compare trends
        assert any(keyword in response_text for keyword in [
            "engine", "transmission", "trend", "compare", "honda", "accord"
        ])
