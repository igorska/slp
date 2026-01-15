# Testing Guide

This document describes the comprehensive feature tests implemented for the NHTSA Vehicle Defect Analysis Agent.

## Overview

The test suite covers all four primary use cases specified in the requirements:

1. **Intake Coordinator**: VIN lookup to quickly assess case viability
2. **Case Attorney**: Symptom-based search to find similar cases
3. **Case Attorney**: Geographic analysis to identify regional patterns
4. **Senior Partner**: Trend analysis to identify emerging defect patterns

## Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Test fixtures and configuration
├── test_vin_lookup.py       # VIN lookup feature tests
├── test_symptom_search.py   # Symptom search feature tests
├── test_geographic_analysis.py  # Geographic analysis tests
├── test_trend_analysis.py   # Trend analysis tests
├── test_integration.py       # Integration and edge case tests
├── README.md                 # Detailed test documentation
└── run_tests.sh             # Test runner script
```

## Use Cases Tested

### 1. Intake Coordinator - VIN Lookup

**User Story**: As an intake coordinator, I want to enter a client's VIN and immediately see if there are known defects for that vehicle, so I can quickly determine if the case is worth pursuing.

**Test Coverage**:
- ✅ VIN lookup with known defects and recalls
- ✅ Severity indicators (crashes, fires, injuries, deaths)
- ✅ Component breakdown
- ✅ Vehicle information extraction
- ✅ Handling of vehicles with no defects
- ✅ Invalid VIN format handling
- ✅ Multiple complaints aggregation
- ✅ Recent complaints display
- ✅ Case worth pursuing assessment

**Test File**: `test_vin_lookup.py` (12 test cases)

### 2. Case Attorney - Symptom-Based Search

**User Story**: As a case attorney, I want to search complaints by symptom (e.g., "transmission slipping", "engine stalling at highway speeds") to find similar cases that support my client's claim.

**Test Coverage**:
- ✅ Search by symptom description (transmission slipping, engine stalling, brake failure)
- ✅ Search with make/model/year filters
- ✅ Severity indicators in search results
- ✅ Component frequency breakdown
- ✅ Location information in results
- ✅ Handling of no results scenarios
- ✅ Multiple keyword searches
- ✅ Finding similar cases
- ✅ Year-based filtering
- ✅ Follow-up query workflow with context

**Test File**: `test_symptom_search.py` (12 test cases)

### 3. Case Attorney - Geographic Analysis

**User Story**: As a case attorney, I want to see a map of where complaints are coming from, so I can identify if this is a regional defect pattern (relevant for certain manufacturing plant issues).

**Test Coverage**:
- ✅ Basic geographic distribution queries
- ✅ State-level complaint data
- ✅ Top states identification
- ✅ Regional vs nationwide pattern analysis
- ✅ Severity indicators by state
- ✅ Percentage breakdown by state
- ✅ Manufacturing plant issue identification
- ✅ Map visualization data format
- ✅ Climate-related pattern analysis
- ✅ Follow-up queries with context
- ✅ Component-based geographic filtering
- ✅ Regional concentration threshold detection

**Test File**: `test_geographic_analysis.py` (12 test cases)

### 4. Senior Partner - Trend Analysis

**User Story**: As a senior partner, I want to understand complaint volume trends over time for specific make/model/component combinations, so I can identify emerging defect patterns before they become widely known.

**Test Coverage**:
- ✅ Basic trend analysis queries
- ✅ Make/model/component combination analysis
- ✅ Emerging pattern identification
- ✅ Monthly complaint volume breakdown
- ✅ Percentage change calculations
- ✅ Peak month identification
- ✅ Pattern assessment (emerging/stable/declining)
- ✅ Multiple component comparison
- ✅ Time period specification
- ✅ Early detection of emerging defects
- ✅ Stable pattern identification
- ✅ Declining pattern identification
- ✅ Complete workflow with follow-ups

**Test File**: `test_trend_analysis.py` (13 test cases)

## Additional Test Coverage

### Integration Tests (`test_integration.py`)

- ✅ Comprehensive case analysis workflow
- ✅ Follow-up questions with context persistence
- ✅ Case strength assessment
- ✅ Multi-vehicle comparison
- ✅ Component-specific analysis across models
- ✅ Year range analysis
- ✅ Combined filter queries
- ✅ Specific information requests
- ✅ Health check endpoint
- ✅ Edge cases (empty queries, long queries, special characters)
- ✅ Conversation context persistence across multiple queries

**Total**: 13 additional integration test cases

## Running Tests

### Prerequisites

Install test dependencies:
```bash
pip install -r requirements.txt
```

### Run All Tests

```bash
# Using pytest directly
pytest

# Using the test runner script
./tests/run_tests.sh

# With verbose output
pytest -v

# With detailed output
pytest -vv
```

### Run Specific Test Suites

```bash
# VIN lookup tests
pytest tests/test_vin_lookup.py

# Symptom search tests
pytest tests/test_symptom_search.py

# Geographic analysis tests
pytest tests/test_geographic_analysis.py

# Trend analysis tests
pytest tests/test_trend_analysis.py

# Integration tests
pytest tests/test_integration.py
```

### Run Specific Test

```bash
pytest tests/test_vin_lookup.py::TestVINLookup::test_vin_lookup_with_known_defects
```

### Run with Coverage

```bash
pytest --cov=. --cov-report=html --cov-report=term
```

### Pytest Configuration

The project includes a `pytest.ini` file with default configuration:
- Test discovery: `tests/` directory
- Verbose output by default
- Markers available: `unit`, `integration`, `feature`
- Warnings suppressed for SQLAlchemy deprecations

You can override these settings with command-line arguments.

## Test Database Configuration

### Default: SQLite In-Memory

Tests use an in-memory SQLite database by default for fast execution. This is suitable for most unit and feature tests.

**Note**: The pgvector extension is not available in SQLite, but tests are designed to work without vector operations.

### PostgreSQL Integration Tests

For full integration testing with PostgreSQL and pgvector:

```bash
export TEST_DATABASE_URL="postgresql://user:password@localhost/test_db"
pytest
```

Ensure the test database has the pgvector extension installed:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### Environment Configuration

The test suite automatically loads configuration from the `.env` file through `config.settings`. No need to manually export environment variables - just ensure your `.env` file contains:

```
OPENAI_API_KEY=your-actual-api-key-here
```

## Test Fixtures

### `db_session`
Provides a test database session with isolated test data. Each test gets a fresh database.

### `test_client`
Provides a FastAPI test client with mocked database connections. All database operations use the test database session.

### `sample_vehicle`
Creates a sample Honda Accord 2021 vehicle for testing.

### `sample_complaints`
Creates multiple sample complaints covering different scenarios:
- Transmission slipping complaints
- Engine stalling complaints
- Brake failure complaints
- Battery issues
- Various severity levels (crashes, fires, injuries)

### `sample_recalls`
Creates sample recall records for testing recall-related functionality.

## Test Assertions

Tests verify:
1. **HTTP Status Codes**: All API calls return 200 (success)
2. **Response Structure**: Response contains required fields (`response`, `conversation_id`, `messages`)
3. **Content Validation**: Response text contains relevant keywords related to the query
4. **Context Persistence**: Follow-up queries maintain conversation context
5. **Data Accuracy**: Results match expected patterns based on test data

## Test Data

Test fixtures create realistic sample data:
- **Vehicles**: Honda Accord 2021, Tesla Model 3, Ford F-150
- **Complaints**: Various components (transmission, engine, brakes, battery)
- **Severity**: Different levels of crashes, fires, injuries
- **Geographic Distribution**: Multiple states (CA, TX, FL, NY)
- **Time Distribution**: Complaints across different dates for trend analysis
- **Recalls**: Manufacturer recalls for testing recall-related features

## Continuous Integration

To run tests in CI/CD:

```yaml
# Example GitHub Actions workflow
- name: Run tests
  env:
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  run: |
    pip install -r requirements.txt
    pytest -v --tb=short
```

**Note**: For CI/CD, consider mocking external API calls (OpenAI, NHTSA) to make tests faster and more reliable. See the "Future Enhancements" section for details.

## Troubleshooting

### Tests Fail with Database Errors

- Ensure test database is properly configured
- Check that all required tables can be created
- For SQLite tests, ensure no pgvector-specific operations are used

### Tests Fail with Import Errors

- Install all dependencies: `pip install -r requirements.txt`
- Ensure you're in the project root directory

### Tests Fail with OpenAI API Errors

- Tests require OpenAI API key to be set in `.env` file
- The `config.settings` module automatically loads `OPENAI_API_KEY` from `.env` file
- Ensure your `.env` file contains: `OPENAI_API_KEY=your-actual-api-key-here`
- Tests will make actual API calls to OpenAI (consider mocking for CI/CD)

### Vector Column Issues

- SQLite doesn't support pgvector - tests are designed to work around this
- Use PostgreSQL for full integration testing if vector operations are critical

## Test Statistics

- **Total Test Cases**: 62
- **VIN Lookup Tests**: 12
- **Symptom Search Tests**: 12
- **Geographic Analysis Tests**: 12
- **Trend Analysis Tests**: 13
- **Integration Tests**: 13

## Best Practices

1. **Isolation**: Each test is independent and can run in any order
2. **Fixtures**: Use fixtures for common test data setup
3. **Assertions**: Verify both structure and content of responses
4. **Edge Cases**: Test error conditions and boundary cases
5. **Context**: Test conversation context persistence
6. **Realistic Data**: Use realistic test data that matches production scenarios

## Future Enhancements

Potential test improvements:
- Performance/load testing
- End-to-end testing with real API calls
- More comprehensive edge case coverage
- Visual regression testing for map visualizations
- Stress testing for large datasets
- Security testing for input validation
