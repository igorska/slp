# Feature Tests for NHTSA Vehicle Defect Analysis Agent

This directory contains comprehensive feature tests based on the use cases specified in `USER_GUIDE.md`.

## Test Structure

- `conftest.py`: Pytest fixtures for database and API client setup
- `test_vin_lookup.py`: Tests for VIN lookup feature (Intake Coordinator use case)
- `test_symptom_search.py`: Tests for symptom-based search (Case Attorney use case)
- `test_geographic_analysis.py`: Tests for geographic distribution analysis (Case Attorney use case)
- `test_trend_analysis.py`: Tests for trend analysis (Senior Partner use case)
- `test_integration.py`: Integration tests and additional edge cases

## Use Cases Covered

### 1. Intake Coordinator - VIN Lookup
**User Story**: As an intake coordinator, I want to enter a client's VIN and immediately see if there are known defects for that vehicle, so I can quickly determine if the case is worth pursuing.

**Tests**:
- VIN lookup with known defects
- VIN lookup with recalls
- Severity indicators (crashes, fires, injuries)
- Component breakdown
- Vehicle information
- No defects scenario
- Invalid VIN format
- Multiple complaints aggregation
- Recent complaints display
- Case worth pursuing assessment

### 2. Case Attorney - Symptom-Based Search
**User Story**: As a case attorney, I want to search complaints by symptom (e.g., "transmission slipping", "engine stalling at highway speeds") to find similar cases that support my client's claim.

**Tests**:
- Search by symptom (transmission slipping, engine stalling, brake failure)
- Search with make/model/year filters
- Severity indicators in results
- Component frequency breakdown
- Location information
- No results handling
- Multiple keywords
- Similar cases finding
- Year filter
- Follow-up query workflow

### 3. Case Attorney - Geographic Analysis
**User Story**: As a case attorney, I want to see a map of where complaints are coming from, so I can identify if this is a regional defect pattern (relevant for certain manufacturing plant issues).

**Tests**:
- Basic geographic distribution
- State-level data
- Top states identification
- Regional vs nationwide pattern analysis
- Severity by state
- Percentage breakdown
- Manufacturing plant analysis
- Map visualization data
- Climate-related analysis
- Follow-up queries
- Component filter
- Regional concentration threshold

### 4. Senior Partner - Trend Analysis
**User Story**: As a senior partner, I want to understand complaint volume trends over time for specific make/model/component combinations, so I can identify emerging defect patterns before they become widely known.

**Tests**:
- Basic trend analysis
- Make/model/component combination analysis
- Emerging pattern identification
- Monthly breakdown
- Percentage change calculation
- Peak month identification
- Pattern assessment (emerging/stable/declining)
- Multiple components comparison
- Time period specification
- Early detection of emerging defects
- Stable pattern identification
- Declining pattern identification
- Complete workflow

## Running Tests

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/test_vin_lookup.py
```

### Run with verbose output
```bash
pytest -v
```

### Run specific test
```bash
pytest tests/test_vin_lookup.py::TestVINLookup::test_vin_lookup_with_known_defects
```

### Run with coverage
```bash
pytest --cov=. --cov-report=html
```

## Test Database

Tests use an in-memory SQLite database by default for fast execution. To use PostgreSQL for integration tests, set the `TEST_DATABASE_URL` environment variable:

```bash
export TEST_DATABASE_URL="postgresql://user:password@localhost/test_db"
pytest
```

## Test Fixtures

- `db_session`: Provides a test database session
- `test_client`: Provides a FastAPI test client with mocked database
- `sample_vehicle`: Creates a sample Honda Accord vehicle
- `sample_complaints`: Creates sample complaints for testing
- `sample_recalls`: Creates sample recalls for testing

## Additional Test Coverage

The integration tests (`test_integration.py`) cover:
- Comprehensive case analysis
- Follow-up questions with context
- Case strength assessment
- Multi-vehicle comparison
- Component-specific analysis
- Year range analysis
- Combined filters
- Specific information requests
- Health check endpoint
- Edge cases (empty query, long query, special characters)
- Conversation context persistence

## Notes

- Tests mock the database connection to use test data
- Tests verify both response structure and content
- Tests check for relevant keywords in responses (since agent responses are natural language)
- All tests are designed to be independent and can run in any order
