# NHTSA Vehicle Defect Analysis Agent - User Guide

## Overview

The NHTSA Vehicle Defect Analysis Agent is an AI-powered assistant that helps SLP attorneys quickly assess vehicle defect cases by analyzing NHTSA complaints and recalls data. The agent can answer questions about known defects, recalls, complaint patterns, geographic distribution, trends, and case strength.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Use Case Patterns](#use-case-patterns)
   - [Intake Coordinator Use Cases](#intake-coordinator-use-cases)
   - [Case Attorney Use Cases](#case-attorney-use-cases)
   - [Senior Partner Use Cases](#senior-partner-use-cases)
3. [API Reference](#api-reference)
4. [Query Examples](#query-examples)
5. [Understanding Responses](#understanding-responses)

---

## Quick Start

### Basic Query Format

```bash
POST /api/query
Content-Type: application/json

{
  "query": "Your question here",
  "conversation_id": null  # Optional: for follow-up questions
}
```

### Example: First Query

```json
{
  "query": "My 2021 Honda Accord keeps having transmission problems",
  "conversation_id": null
}
```

### Example: Follow-up Query

```json
{
  "query": "What about 2020 models?",
  "conversation_id": "abc-123-def"  # From previous response
}
```

---

## Use Case Patterns

### Intake Coordinator Use Cases

Intake coordinators need quick, comprehensive assessments when clients call with vehicle defect complaints.

#### 1. **Comprehensive Case Analysis** (Recommended for Intake)

**Pattern**: Natural language description of the problem

**Use When**: A client calls with a vehicle defect complaint and you need a complete assessment.

**Example Queries**:
```
"My 2021 Honda Accord keeps having transmission problems"
"2020 Ford F-150 with brake issues"
"Client reports their 2019 Toyota Camry has engine stalling"
"2022 Tesla Model 3 with battery problems"
"2018 Chevrolet Silverado transmission slipping"
```

**What You Get**:
- ✅ Is this a known issue? (similar complaints count)
- ✅ Is there a recall? (manufacturer acknowledgment)
- ✅ How widespread? (isolated vs pattern)
- ✅ Case strength? (crashes, injuries, fires, deaths)
- ✅ Geographic pattern? (regional vs nationwide)
- ✅ Trend analysis? (increasing, decreasing, stable)

**Response Includes**:
- Known issue status with similar complaints count
- Recall status with recall numbers and dates
- Widespread pattern assessment
- Case strength score (0-100) with severity indicators
- Geographic distribution analysis
- Trend direction (emerging, stable, declining)
- Human-readable summary

---

#### 2. **VIN Lookup**

**Pattern**: Provide a VIN to get immediate defect information

**Use When**: Client provides their VIN and you want to see known defects and recalls for that specific vehicle.

**VIN Format Support**:
- **11-character VINs** (partial VINs): This is the standard format in NHTSA data (99.7% of all VINs). The system will search for all vehicles matching this partial VIN prefix. This is the most reliable format for lookups.
- **17-character VINs** (full VINs): Complete vehicle identification. The system accepts full VINs, but note that NHTSA complaint data only contains 11-character partial VINs for privacy reasons. If no exact match is found, the system will automatically try searching with the rightmost 11 characters as a fallback.

**Example Queries**:
```
"Look up defects for VIN 1HGCV1F30MA123456"
"What defects are known for VIN 5YJ3E1EA1KF123456?"
"Check VIN 1FTFW1E50MFC12345 for recalls"
"Look up VIN 1FAPP6045NH"  # 11-character partial VIN
```

**What You Get**:
- Vehicle information (make, model, year, trim) - decoded from NHTSA vPIC API when available
- Complaints count for this specific VIN (or matching VINs for partial VINs)
- Recalls count applicable to this vehicle
- Severity indicators (crashes, fires, injuries, deaths)
- Component breakdown
- Recent complaints details
- Applicable recalls with descriptions

**Important Notes**:
- **11-character VINs are the standard**: NHTSA complaint data contains 11-character partial VINs (99.7% of all VINs). This is intentional for privacy - NHTSA doesn't store full 17-character VINs in their public database.
- **Multiple Matches**: If a partial VIN matches multiple vehicles, the system will return a list of matches with vehicle details and complaint counts, allowing you to select the specific vehicle or provide more VIN characters.
- **17-character VINs**: If you provide a full 17-character VIN and no exact match is found, the system automatically searches using the rightmost 11 characters.

---

### Case Attorney Use Cases

Case attorneys need detailed analysis to build cases and find similar complaints.

#### 3. **Symptom-Based Search**

**Pattern**: Search for complaints by symptom description

**Use When**: You want to find similar cases with specific symptoms or problems.

**Example Queries**:
```
"Find complaints about transmission slipping in Honda vehicles"
"Search for brake failure complaints in 2020 Ford F-150"
"Show me complaints about engine stalling in Toyota Camry 2019"
"Find airbag deployment issues in 2018 vehicles"
"Search for complaints about sudden acceleration in Tesla"
```

**With Filters**:
```
"Find transmission problems in 2021 Honda Accord"
"Search for brake issues in Ford F-150 from 2020"
"Show engine problems in 2019 Toyota Camry"
```

**What You Get**:
- List of similar complaints with details
- Severity summary (crashes, fires, injuries)
- Component frequency breakdown
- Complaint details (date, location, description)
- Results count

---

#### 4. **Geographic Analysis**

**Pattern**: Understand where complaints are coming from

**Use When**: You need to determine if a defect is regional (climate-related, local dealer issue) or nationwide (manufacturing defect).

**Example Queries**:
```
"Show me geographic distribution of complaints for 2021 Honda Accord transmission problems"
"Where are most brake complaints coming from for 2020 Ford F-150?"
"What states have the most complaints about 2019 Toyota Camry engine issues?"
"Geographic analysis of Tesla Model 3 battery complaints"
"Show complaint distribution by state for 2018 Chevrolet Silverado"
```

**What You Get**:
- Complaint count by state
- Percentage distribution
- Top states with most complaints
- Regional vs nationwide pattern analysis
- Severity indicators by state (crashes, fires, injuries)

**Interpretation**:
- **Regional concentration** (>50% in top 10 states): May indicate climate-related issues, regional dealer problems, or local manufacturing defects
- **Nationwide distribution**: Likely a systemic manufacturing defect

---

#### 5. **Trend Analysis**

**Pattern**: Understand complaint volume trends over time

**Use When**: You want to see if a defect pattern is emerging, stable, or declining.

**Example Queries**:
```
"Show me complaint trends for 2021 Honda Accord transmission problems"
"What's the trend for brake complaints in 2020 Ford F-150?"
"Analyze complaint volume trends for 2019 Toyota Camry engine issues"
"Trend analysis for Tesla Model 3 battery problems over the last 24 months"
```

**What You Get**:
- Monthly complaint counts
- Trend direction (increasing, decreasing, stable)
- Percentage change
- Peak month identification
- Pattern assessment (emerging, stable, declining)

**Interpretation**:
- **Increasing trend** (>20% increase): Emerging pattern, may indicate growing problem
- **Stable trend**: Consistent issue over time
- **Decreasing trend** (>20% decrease): Problem may be resolved or declining

---

#### 6. **Case Strength Assessment**

**Pattern**: Get case strength indicators and scoring

**Use When**: You need to quickly assess if a case is worth pursuing based on severity and volume.

**Example Queries**:
```
"What's the case strength for 2021 Honda Accord transmission problems?"
"Assess case strength for brake issues in 2020 Ford F-150"
"Case strength indicators for 2019 Toyota Camry engine stalling"
"Evaluate case strength for Tesla Model 3 battery defects"
```

**What You Get**:
- Case strength score (0-100)
- Strength level (Strong, Moderate, Weak, Very Weak)
- Total complaints count
- Severity metrics (crashes, fires, injuries, deaths)
- Recall status
- Assessment summary

**Score Breakdown**:
- **70-100 (Strong)**: High complaint volume, severe incidents, recalls present
- **40-69 (Moderate)**: Moderate volume, some severity indicators
- **20-39 (Weak)**: Low volume, limited severity
- **0-19 (Very Weak)**: Very few complaints, minimal severity

---

### Senior Partner Use Cases

Senior partners need strategic insights for case prioritization and resource allocation.

#### 7. **Multi-Vehicle Comparison**

**Pattern**: Compare defect patterns across multiple vehicles

**Example Queries**:
```
"Compare transmission problems between 2021 Honda Accord and 2021 Toyota Camry"
"Compare brake issues in 2020 Ford F-150 vs 2020 Chevrolet Silverado"
"Which has more severe problems: 2019 Tesla Model 3 or 2019 Nissan Leaf?"
```

**Strategy**: Ask multiple queries and compare results, or use follow-up questions in the same conversation.

---

#### 8. **Component-Specific Analysis**

**Pattern**: Focus on specific components across multiple models

**Example Queries**:
```
"Analyze transmission problems across all 2021 Honda models"
"Show me all brake-related recalls for Ford vehicles from 2020"
"Component analysis: airbag issues in 2018-2020 vehicles"
```

---

#### 9. **Year Range Analysis**

**Pattern**: Analyze defects across model years

**Example Queries**:
```
"Compare transmission problems in 2019, 2020, and 2021 Honda Accord"
"Trend analysis for brake issues in Ford F-150 from 2018 to 2022"
"Year-over-year comparison of engine problems in Toyota Camry"
```

---

## Advanced Query Patterns

### Combining Filters

You can combine multiple filters in natural language:

```
"Find transmission slipping complaints in 2021 Honda Accord with crashes"
"Show me brake failure in 2020 Ford F-150 from California"
"Engine stalling in 2019 Toyota Camry with injuries reported"
```

### Follow-up Questions

The agent maintains conversation context, so you can ask follow-ups:

```
Query 1: "My 2021 Honda Accord has transmission problems"
Response: [Provides comprehensive analysis]

Query 2 (follow-up): "What about 2020 models?"
Response: [Compares to 2020 models]

Query 3 (follow-up): "Show me the geographic distribution"
Response: [Shows geographic analysis for same vehicle/issue]
```

### Specific Information Requests

You can ask for specific aspects:

```
"Just show me the recall status for 2021 Honda Accord transmission"
"What's the case strength score for this issue?"
"Show me only the geographic distribution"
```

---

## Query Examples by Scenario

### Scenario 1: New Client Intake Call

**Client says**: "My 2021 Honda Accord transmission keeps slipping, and I almost got into an accident."

**Query**:
```json
{
  "query": "My 2021 Honda Accord transmission keeps slipping and almost caused an accident",
  "conversation_id": null
}
```

**What to look for in response**:
- Known issue status (similar complaints)
- Recall status
- Case strength score
- Severity indicators (crashes, injuries)

---

### Scenario 2: Researching Similar Cases

**Need**: Find similar cases to build a class action

**Query**:
```json
{
  "query": "Find all complaints about transmission slipping in 2021 Honda Accord",
  "conversation_id": null
}
```

**Follow-up**:
```json
{
  "query": "Show me the geographic distribution of these complaints",
  "conversation_id": "abc-123-def"
}
```

---

### Scenario 3: Assessing Case Viability

**Need**: Quick assessment to decide if case is worth pursuing

**Query**:
```json
{
  "query": "What's the case strength for brake failure in 2020 Ford F-150?",
  "conversation_id": null
}
```

**What to look for**:
- Case strength score (aim for 40+)
- Total complaints (aim for 20+)
- Severity indicators (crashes, fires, injuries)
- Recall status (recalls strengthen case)

---

### Scenario 4: VIN Verification

**Client provides**: VIN `1HGCV1F30MA123456` (17-character) or `1FAPP6045NH` (11-character partial)

**Query**:
```json
{
  "query": "Look up defects for VIN 1HGCV1F30MA123456",
  "conversation_id": null
}
```

Or for partial VIN:
```json
{
  "query": "Look up defects for VIN 1FAPP6045NH",
  "conversation_id": null
}
```

**What to look for**:
- Specific complaints for this VIN (or matching VINs if partial)
- Applicable recalls
- Severity indicators
- If multiple matches found, select the correct vehicle from the list

---

### Scenario 5: Trend Analysis for Strategy

**Need**: Understand if problem is getting worse

**Query**:
```json
{
  "query": "Show me complaint trends for 2021 Honda Accord transmission problems over the last 24 months",
  "conversation_id": null
}
```

**What to look for**:
- Increasing trend = emerging problem (good for case)
- Stable trend = consistent issue
- Decreasing trend = may be resolved

---

### Scenario 6: Geographic Pattern Analysis

**Need**: Determine if issue is regional (climate/dealer) or nationwide (manufacturing)

**Query**:
```json
{
  "query": "Show geographic distribution of brake complaints for 2020 Ford F-150",
  "conversation_id": null
}
```

**What to look for**:
- Regional concentration = may be climate/dealer related
- Nationwide distribution = likely manufacturing defect

---

## Understanding Responses

### Response Structure

```json
{
  "response": "Human-readable summary...",
  "conversation_id": "abc-123-def",
  "messages": [...]
}
```

### Key Metrics to Watch

1. **Similar Complaints Count**: Higher = stronger pattern
2. **Recall Status**: Recalls = manufacturer acknowledgment
3. **Case Strength Score**: 
   - 70-100: Strong case
   - 40-69: Moderate case
   - 20-39: Weak case
   - 0-19: Very weak case
4. **Severity Indicators**:
   - Crashes: Safety concern
   - Fires: High severity
   - Injuries: Personal injury potential
   - Deaths: Highest severity
5. **Geographic Pattern**:
   - Regional: May indicate climate/dealer issues
   - Nationwide: Likely manufacturing defect
6. **Trend Direction**:
   - Increasing: Emerging problem
   - Stable: Consistent issue
   - Decreasing: May be resolved

---

## Best Practices

### 1. Start with Comprehensive Analysis

For new cases, use the comprehensive case analysis pattern:
```
"My [YEAR] [MAKE] [MODEL] has [PROBLEM DESCRIPTION]"
```

### 2. Use Follow-up Questions

The agent maintains context, so ask follow-ups:
- "What about [different year/model]?"
- "Show me the geographic distribution"
- "What's the trend?"

### 3. Be Specific

More specific queries yield better results:
- ✅ "2021 Honda Accord transmission slipping"
- ❌ "Honda problems"

### 4. Include Severity Information

Mention severity in your query:
- "transmission slipping that caused an accident"
- "brake failure with injuries"
- "engine fire"

### 5. Use VIN When Available

VIN lookups provide vehicle-specific information:
- "Look up VIN [VIN_NUMBER]"

---

## Common Query Templates

### Template 1: Comprehensive Case Analysis
```
"My [YEAR] [MAKE] [MODEL] has [PROBLEM]"
```

### Template 2: Symptom Search
```
"Find complaints about [SYMPTOM] in [MAKE] [MODEL]"
```

### Template 3: Geographic Analysis
```
"Show geographic distribution of [PROBLEM] for [YEAR] [MAKE] [MODEL]"
```

### Template 4: Trend Analysis
```
"Show complaint trends for [YEAR] [MAKE] [MODEL] [PROBLEM]"
```

### Template 5: Case Strength
```
"What's the case strength for [PROBLEM] in [YEAR] [MAKE] [MODEL]?"
```

### Template 6: VIN Lookup
```
"Look up defects for VIN [VIN_NUMBER]"
```

**Note**: 
- Supports both 11-character (partial) and 17-character (full) VINs
- **11-character VINs are recommended** - this matches the NHTSA data format (99.7% of VINs in the database)
- Partial VINs will search for all matching vehicles
- Full 17-character VINs will automatically fall back to the rightmost 11 characters if no exact match is found

### Template 7: Recall Check
```
"Are there recalls for [YEAR] [MAKE] [MODEL] [COMPONENT]?"
```

---

## Troubleshooting

### No Results Found

**Possible reasons**:
- Very new or rare issue
- Incorrect make/model/year
- Issue not yet reported to NHTSA
- VIN not found in database (for VIN lookups)

**Try**:
- Broaden search (remove year filter)
- Search by component only
- Check spelling of make/model
- For VIN lookups: 
  - Use 11-character partial VINs (most reliable, matches NHTSA data format)
  - If you have a 17-character VIN, the system will automatically try the rightmost 11 characters if no exact match is found
  - Note: NHTSA data only contains 11-character partial VINs, so full 17-character VINs may not find exact matches

### Low Case Strength Score

**Possible reasons**:
- Few complaints
- No severity indicators
- No recalls

**Consider**:
- May still be worth investigating if severity is high
- Check if issue is emerging (increasing trend)
- Look for similar issues in related models

### Regional vs Nationwide

**Regional concentration**:
- May indicate climate-related issues
- Could be regional dealer problems
- May still be valid case if pattern is clear

**Nationwide distribution**:
- Stronger indicator of manufacturing defect
- Better for class action potential

---

## API Reference

### Endpoint: POST `/api/query`

**Request**:
```json
{
  "query": "string",
  "conversation_id": "string | null"
}
```

**Response**:
```json
{
  "response": "string",
  "conversation_id": "string",
  "messages": [...]
}
```

### Endpoint: POST `/api/query/stream`

Streaming version for real-time responses (Server-Sent Events).

**Request**: Same as `/api/query`

**Response**: Server-Sent Events (SSE) stream with chunks:
```
data: {"content": "chunk text", "done": false}

data: {"done": true, "conversation_id": "abc-123-def"}
```

**Note**: The streaming endpoint provides character-by-character streaming of the complete response for better UX. The conversation is automatically persisted to the database after streaming completes, just like the non-streaming endpoint.

Use this endpoint for real-time streaming responses in web applications.

### Endpoint: GET `/api/health`

Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### Endpoint: GET `/api/stats`

Database statistics.

**Response**:
```json
{
  "vehicles": 12345,
  "complaints": 1234567,
  "recalls": 89012,
  "components": 345678
}
```

### Endpoint: GET `/api/conversations`

List all conversations, ordered by most recently updated.

**Response**:
```json
{
  "conversations": [
    {
      "conversation_id": "abc-123-def",
      "title": "My 2021 Honda Accord...",
      "created_at": "2024-01-01T12:00:00",
      "updated_at": "2024-01-01T12:05:00",
      "preview": "Based on my analysis..."
    }
  ]
}
```

**Note**: Conversation titles are automatically generated from the first user message (first 50 characters). The preview shows the last assistant message (first 100 characters).

### Endpoint: GET `/api/conversations/{conversation_id}`

Get a specific conversation by ID with full message history.

**Response**:
```json
{
  "conversation_id": "abc-123-def",
  "title": "My 2021 Honda Accord...",
  "messages": [
    {
      "role": "human",
      "content": "My 2021 Honda Accord has transmission problems"
    },
    {
      "role": "assistant",
      "content": "Based on my analysis..."
    }
  ],
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:05:00"
}
```

**Note**: Returns 404 if conversation not found. The title is auto-generated from the first user message.

### Endpoint: DELETE `/api/conversations/{conversation_id}`

Delete a conversation.

**Response**:
```json
{
  "message": "Conversation deleted successfully"
}
```

---

## Support

For questions or issues:
1. Check this guide first
2. Review example queries
3. Try different query patterns
4. Use follow-up questions to refine results

---

## Additional Features

### Conversation Management

The system automatically saves all conversations to the database. You can:

- **List conversations**: `GET /api/conversations` - See all your previous conversations (ordered by most recently updated)
- **Retrieve conversation**: `GET /api/conversations/{conversation_id}` - Get full conversation history with all messages
- **Delete conversation**: `DELETE /api/conversations/{conversation_id}` - Remove a conversation

**Features**:
- Conversations are automatically created when you send your first query
- Each conversation is updated with each follow-up question
- Conversation titles are auto-generated from the first user message (first 50 characters)
- Full message history is maintained for context in follow-up questions
- Both streaming and non-streaming endpoints persist conversations automatically

### Streaming Responses

For real-time user experience, use the streaming endpoint:

**POST** `/api/query/stream`

This endpoint streams responses as Server-Sent Events (SSE), allowing you to display responses as they're generated rather than waiting for the complete response.

---

## Version

This guide is for version 1.0.0 of the NHTSA Vehicle Defect Analysis Agent.
