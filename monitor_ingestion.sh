#!/bin/bash
echo "Monitoring ingestion progress..."
echo "Press Ctrl+C to stop monitoring"
echo ""
while true; do
    echo "=== $(date) ==="
    curl -s http://localhost:8000/api/stats | python3 -m json.tool
    echo ""
    sleep 60
done
