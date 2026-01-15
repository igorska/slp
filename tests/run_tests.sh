#!/bin/bash
# Test runner script for NHTSA Vehicle Defect Analysis Agent

echo "Running feature tests for NHTSA Vehicle Defect Analysis Agent..."
echo ""

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "pytest is not installed. Installing test dependencies..."
    pip install -r requirements.txt
fi

# Run tests with coverage
echo "Running all tests..."
pytest -v --tb=short

echo ""
echo "Test run complete!"
