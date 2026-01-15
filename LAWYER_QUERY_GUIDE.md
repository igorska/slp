# NHTSA Vehicle Defect Analysis System - Lawyer Query Guide

## Overview

This system helps you quickly assess vehicle defect cases by analyzing NHTSA complaints and recalls data. Use natural language queries to get comprehensive case assessments, find similar complaints, analyze trends, and evaluate case strength—all in seconds.

**System Access**: The system is available via API endpoint or web interface. All queries use natural language—just describe what you need to know.

---

## Quick Start for Lawyers

### Basic Query Format

Simply ask your question in natural language:

```
"My 1992 FORD THUNDERBIRD transmission keeps slipping and almost caused an accident"
```

The system will automatically:
- ✅ Check if this is a known issue
- ✅ Find similar complaints
- ✅ Check for manufacturer recalls
- ✅ Assess case strength
- ✅ Analyze geographic patterns
- ✅ Evaluate trends

---

## Common Legal Workflows

### Workflow 1: Initial Client Intake Assessment

**When to Use**: A potential client calls with a vehicle defect complaint. You need to quickly assess if the case is worth pursuing.

#### Recommended Query Pattern

Simply describe the client's problem:

```
"My 2021 Honda Accord transmission keeps slipping"
"2020 Ford F-150 with brake failure issues"
"Client reports 2019 Toyota Camry engine stalling"
"2022 Tesla Model 3 battery problems"
```

#### What to Look For in the Response

**1. Known Issue Status**
- ✅ **Good sign**: "Found 50+ similar complaints"
- ⚠️ **Caution**: "Found 5-20 similar complaints" (may still be viable)
- ❌ **Weak**: "No similar complaints found" (very new or rare issue)

**2. Recall Status**
- ✅ **Strong**: "Found 3 recall(s)" - Manufacturer has acknowledged the defect
- ⚠️ **Moderate**: "No active recalls found" - But pattern may still exist

**3. Case Strength Score** (0-100 scale)
- ✅ **70-100 (Strong)**: High complaint volume, severe incidents, recalls present → **Pursue aggressively**
- ✅ **40-69 (Moderate)**: Moderate volume, some severity → **Worth investigating**
- ⚠️ **20-39 (Weak)**: Low volume, limited severity → **Consider if severity is high**
- ❌ **0-19 (Very Weak)**: Very few complaints → **May not be viable**

**4. Severity Indicators**
- **Crashes**: Safety concern, potential for personal injury claims
- **Fires**: High severity, strong case element
- **Injuries**: Personal injury potential
- **Deaths**: Highest severity, strongest case

**5. Geographic Pattern**
- **Nationwide distribution**: Stronger indicator of manufacturing defect → **Better for class action**
- **Regional concentration**: May indicate climate/dealer issues → **Still valid but different strategy**

#### Decision Framework

| Case Strength | Complaints | Severity | Recalls | Action |
|--------------|-----------|----------|---------|--------|
| Strong (70-100) | 50+ | Crashes/Fires/Injuries | Yes | **Pursue aggressively** |
| Moderate (40-69) | 20-49 | Some severity | Maybe | **Worth investigating** |
| Weak (20-39) | 5-19 | Limited | No | **Consider if severity high** |
| Very Weak (0-19) | <5 | Minimal | No | **May not be viable** |

---

### Workflow 2: VIN-Specific Case Research

**When to Use**: Client provides their VIN. You want to see known defects and recalls for that specific vehicle.

#### Query Pattern

```
"Look up defects for VIN 1HGCV1F30MA123456"
"Check VIN 5YJ3E1EA1KF123456 for recalls"
"What defects are known for VIN 1FTFW1E50MFC12345?"
```

**VIN Format Support**:
- **11-character VINs** (partial): Most common in NHTSA data. System searches all vehicles matching this prefix.
- **17-character VINs** (full): Complete identification. If no exact match, system automatically tries rightmost 11 characters.

#### What You Get

- Vehicle information (make, model, year, trim)
- Complaints count for this specific VIN
- Applicable recalls
- Severity indicators (crashes, fires, injuries, deaths)
- Component breakdown
- Recent complaints with details

#### Multiple Matches

If a partial VIN matches multiple vehicles, the system returns a list. Select the specific vehicle or provide the full VIN.

---

### Workflow 3: Building a Class Action Case

**When to Use**: You have a potential class action and need to find similar cases, analyze patterns, and assess viability.

#### Step 1: Find Similar Complaints

```
"Find all complaints about transmission slipping in 2021 Honda Accord"
"Search for brake failure complaints in 2020 Ford F-150"
"Show me complaints about engine stalling in 2019 Toyota Camry"
```

#### Step 2: Analyze Geographic Distribution

**Follow-up query** (use conversation_id from Step 1):
```
"Show me the geographic distribution of these complaints"
```

**Interpretation**:
- **Nationwide distribution**: Stronger for class action (systemic manufacturing defect)
- **Regional concentration**: May indicate climate/dealer issues (different strategy needed)

#### Step 3: Assess Trend

**Follow-up query**:
```
"What's the trend for these complaints?"
```

**Interpretation**:
- **Increasing trend** (>20% increase): Emerging problem → **Good for case**
- **Stable trend**: Consistent issue over time
- **Decreasing trend**: Problem may be resolved → **Less favorable**

#### Step 4: Evaluate Case Strength

**Follow-up query**:
```
"What's the case strength for this issue?"
```

**Class Action Criteria**:
- ✅ 50+ complaints (widespread pattern)
- ✅ Nationwide distribution
- ✅ Increasing or stable trend
- ✅ Severity indicators (crashes, fires, injuries)
- ✅ Recalls present (manufacturer acknowledgment)

---

### Workflow 4: Researching Similar Cases

**When to Use**: You need to find similar cases to build your argument or understand the pattern.

#### Query Pattern

```
"Find complaints about transmission slipping in Honda vehicles"
"Search for brake failure complaints in 2020 Ford F-150"
"Show me complaints about engine stalling in Toyota Camry 2019"
"Find airbag deployment issues in 2018 vehicles"
```

#### With Filters

```
"Find transmission problems in 2021 Honda Accord"
"Search for brake issues in Ford F-150 from 2020"
"Show engine problems in 2019 Toyota Camry"
```

#### What You Get

- List of similar complaints with:
  - NHTSA complaint ID
  - Date of complaint
  - Location (city, state)
  - Component affected
  - Symptom description
  - Severity indicators (crashes, fires, injuries)
- Severity summary across all results
- Component frequency breakdown

---

### Workflow 5: Geographic Pattern Analysis

**When to Use**: You need to determine if a defect is regional (climate-related, local dealer issue) or nationwide (manufacturing defect).

#### Query Pattern

```
"Show me geographic distribution of complaints for 2021 Honda Accord transmission problems"
"Where are most brake complaints coming from for 2020 Ford F-150?"
"What states have the most complaints about 2019 Toyota Camry engine issues?"
"Geographic analysis of Tesla Model 3 battery complaints"
```

#### What You Get

- Complaint count by state
- Percentage distribution
- Top states with most complaints
- Regional vs nationwide pattern analysis
- Severity indicators by state

#### Legal Interpretation

**Regional Concentration** (>50% in top 10 states):
- May indicate climate-related issues (e.g., extreme heat/cold)
- Could be regional dealer problems
- May still be valid case if pattern is clear
- **Strategy**: Focus on regional class or individual cases

**Nationwide Distribution**:
- Stronger indicator of systemic manufacturing defect
- Better for nationwide class action
- **Strategy**: Pursue class action

---

### Workflow 6: Trend Analysis for Case Strategy

**When to Use**: You want to understand if a problem is emerging, stable, or declining to inform your case strategy.

#### Query Pattern

```
"Show me complaint trends for 2021 Honda Accord transmission problems"
"What's the trend for brake complaints in 2020 Ford F-150?"
"Analyze complaint volume trends for 2019 Toyota Camry engine issues"
"Trend analysis for Tesla Model 3 battery problems over the last 24 months"
```

#### What You Get

- Monthly complaint counts
- Trend direction (increasing, decreasing, stable)
- Percentage change
- Peak month identification
- Pattern assessment

#### Legal Strategy Based on Trends

**Increasing Trend** (>20% increase):
- ✅ Emerging pattern detected
- ✅ Good for case (problem is getting worse)
- ✅ May indicate manufacturer awareness without action
- **Strategy**: Emphasize growing problem in arguments

**Stable Trend**:
- ✅ Consistent issue over time
- ✅ Shows ongoing problem
- **Strategy**: Emphasize persistent nature of defect

**Decreasing Trend** (>20% decrease):
- ⚠️ Problem may be resolved
- ⚠️ May indicate recall effectiveness
- **Strategy**: Focus on historical impact, may be less favorable for ongoing cases

---

### Workflow 7: Case Strength Assessment

**When to Use**: You need to quickly assess if a case is worth pursuing based on severity and volume.

#### Query Pattern

```
"What's the case strength for 2021 Honda Accord transmission problems?"
"Assess case strength for brake issues in 2020 Ford F-150"
"Case strength indicators for 2019 Toyota Camry engine stalling"
"Evaluate case strength for Tesla Model 3 battery defects"
```

#### What You Get

- Case strength score (0-100)
- Strength level (Strong, Moderate, Weak, Very Weak)
- Total complaints count
- Severity metrics (crashes, fires, injuries, deaths)
- Recall status
- Assessment summary

#### Score Interpretation

**70-100 (Strong)**:
- High complaint volume (50+)
- Severe incidents (crashes, fires, injuries)
- Recalls present
- **Action**: Pursue aggressively, strong settlement potential

**40-69 (Moderate)**:
- Moderate volume (20-49 complaints)
- Some severity indicators
- May or may not have recalls
- **Action**: Worth investigating, good potential

**20-39 (Weak)**:
- Low volume (5-19 complaints)
- Limited severity
- **Action**: Consider if severity is high (fires, injuries)

**0-19 (Very Weak)**:
- Very few complaints (<5)
- Minimal severity
- **Action**: May not be viable unless unique circumstances

---

## Advanced Query Patterns

### Combining Multiple Filters

You can combine filters in natural language:

```
"Find transmission slipping complaints in 2021 Honda Accord with crashes"
"Show me brake failure in 2020 Ford F-150 from California"
"Engine stalling in 2019 Toyota Camry with injuries reported"
```

### Follow-up Questions (Conversation Context)

The system maintains conversation context. Use follow-up questions:

**Example Conversation**:

```
Query 1: "My 2021 Honda Accord has transmission problems"
Response: [Provides comprehensive analysis]

Query 2: "What about 2020 models?"
Response: [Compares to 2020 models using context from Query 1]

Query 3: "Show me the geographic distribution"
Response: [Shows geographic analysis for same vehicle/issue]
```

**Useful Follow-ups**:
- "What about [different year/model]?"
- "Show me the geographic distribution"
- "What's the trend?"
- "Are there recalls for this?"

### Specific Information Requests

Ask for specific aspects:

```
"Just show me the recall status for 2021 Honda Accord transmission"
"What's the case strength score for this issue?"
"Show me only the geographic distribution"
```

---

## Real-World Query Examples

### Example 1: New Client Intake Call

**Client says**: "My 2021 Honda Accord transmission keeps slipping, and I almost got into an accident."

**Your Query**:
```
"My 2021 Honda Accord transmission keeps slipping and almost caused an accident"
```

**What to Check**:
1. Similar complaints count (aim for 20+)
2. Recall status (recalls strengthen case)
3. Case strength score (aim for 40+)
4. Severity indicators (crashes, injuries)

**Decision**: If case strength is 40+ with similar complaints and severity, worth pursuing.

---

### Example 2: Building Class Action Research

**Need**: Find similar cases to build a class action.

**Query 1**:
```
"Find all complaints about transmission slipping in 2021 Honda Accord"
```

**Query 2** (follow-up):
```
"Show me the geographic distribution of these complaints"
```

**Query 3** (follow-up):
```
"What's the trend for these complaints?"
```

**Query 4** (follow-up):
```
"What's the case strength for this issue?"
```

**Decision**: If nationwide distribution, 50+ complaints, increasing trend, and case strength 70+, strong class action potential.

---

### Example 3: Quick Case Viability Check

**Need**: Quick assessment to decide if case is worth pursuing.

**Query**:
```
"What's the case strength for brake failure in 2020 Ford F-150?"
```

**Decision Criteria**:
- Case strength 40+ → Worth investigating
- 20+ complaints → Good volume
- Severity indicators → Stronger case
- Recalls present → Manufacturer acknowledgment

---

### Example 4: VIN Verification

**Client provides**: VIN `1HGCV1F30MA123456` (17-character) or `1FAPP6045NH` (11-character partial)

**Query**:
```
"Look up defects for VIN 1HGCV1F30MA123456"
```

Or for partial VIN:
```
"Look up defects for VIN 1FAPP6045NH"
```

**What to Check**:
- Specific complaints for this VIN
- Applicable recalls
- Severity indicators
- If multiple matches found, select correct vehicle from list

---

### Example 5: Trend Analysis for Strategy

**Need**: Understand if problem is getting worse.

**Query**:
```
"Show me complaint trends for 2021 Honda Accord transmission problems over the last 24 months"
```

**Interpretation**:
- Increasing trend = Emerging problem (good for case)
- Stable trend = Consistent issue
- Decreasing trend = May be resolved (less favorable)

---

### Example 6: Geographic Pattern Analysis

**Need**: Determine if issue is regional or nationwide.

**Query**:
```
"Show geographic distribution of brake complaints for 2020 Ford F-150"
```

**Interpretation**:
- Regional concentration = May be climate/dealer related
- Nationwide distribution = Likely manufacturing defect (better for class action)

---

## Query Templates for Common Scenarios

### Template 1: Initial Case Assessment
```
"My [YEAR] [MAKE] [MODEL] has [PROBLEM]"
```
**Example**: "My 2021 Honda Accord has transmission slipping"

### Template 2: VIN Lookup
```
"Look up defects for VIN [VIN_NUMBER]"
```
**Example**: "Look up defects for VIN 1HGCV1F30MA123456"

### Template 3: Finding Similar Cases
```
"Find complaints about [SYMPTOM] in [YEAR] [MAKE] [MODEL]"
```
**Example**: "Find complaints about transmission slipping in 2021 Honda Accord"

### Template 4: Geographic Analysis
```
"Show geographic distribution of [PROBLEM] for [YEAR] [MAKE] [MODEL]"
```
**Example**: "Show geographic distribution of transmission problems for 2021 Honda Accord"

### Template 5: Trend Analysis
```
"Show complaint trends for [YEAR] [MAKE] [MODEL] [PROBLEM]"
```
**Example**: "Show complaint trends for 2021 Honda Accord transmission problems"

### Template 6: Case Strength
```
"What's the case strength for [PROBLEM] in [YEAR] [MAKE] [MODEL]?"
```
**Example**: "What's the case strength for transmission problems in 2021 Honda Accord?"

### Template 7: Recall Check
```
"Are there recalls for [YEAR] [MAKE] [MODEL] [COMPONENT]?"
```
**Example**: "Are there recalls for 2021 Honda Accord transmission?"

---

## Understanding System Responses

### Key Metrics for Legal Assessment

**1. Similar Complaints Count**
- **50+**: Strong pattern, good for class action
- **20-49**: Moderate pattern, viable case
- **5-19**: Weak pattern, consider if severity high
- **<5**: Very weak, may not be viable

**2. Recall Status**
- **Recalls present**: Manufacturer acknowledgment → **Stronger case**
- **No recalls**: But pattern may still exist → **Moderate case**

**3. Case Strength Score (0-100)**
- **70-100 (Strong)**: Pursue aggressively
- **40-69 (Moderate)**: Worth investigating
- **20-39 (Weak)**: Consider if severity high
- **0-19 (Very Weak)**: May not be viable

**4. Severity Indicators**
- **Crashes**: Safety concern, personal injury potential
- **Fires**: High severity, strong case element
- **Injuries**: Personal injury claims
- **Deaths**: Highest severity, strongest case

**5. Geographic Pattern**
- **Nationwide**: Manufacturing defect → Better for class action
- **Regional**: Climate/dealer issues → Different strategy

**6. Trend Direction**
- **Increasing**: Emerging problem → Good for case
- **Stable**: Consistent issue
- **Decreasing**: May be resolved → Less favorable

---

## Best Practices for Lawyers

### 1. Start with Comprehensive Analysis

For new cases, use the comprehensive pattern:
```
"My [YEAR] [MAKE] [MODEL] has [PROBLEM DESCRIPTION]"
```

This gives you everything you need in one query.

### 2. Use Follow-up Questions

The system maintains context. Ask follow-ups:
- "What about [different year/model]?"
- "Show me the geographic distribution"
- "What's the trend?"
- "What's the case strength?"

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

### 6. Document Your Queries

Save conversation IDs to reference later. The system automatically saves all conversations.

---

## Troubleshooting

### No Results Found

**Possible reasons**:
- Very new or rare issue
- Incorrect make/model/year
- Issue not yet reported to NHTSA
- VIN not found in database

**Try**:
- Broaden search (remove year filter)
- Search by component only
- Check spelling of make/model
- For VIN lookups: Verify VIN format (11 or 17 characters), try partial VIN if full VIN doesn't match

### Low Case Strength Score

**Possible reasons**:
- Few complaints
- No severity indicators
- No recalls

**Consider**:
- May still be worth investigating if severity is high (fires, injuries)
- Check if issue is emerging (increasing trend)
- Look for similar issues in related models

### Regional vs Nationwide

**Regional concentration**:
- May indicate climate-related issues
- Could be regional dealer problems
- May still be valid case if pattern is clear
- **Strategy**: Focus on regional class or individual cases

**Nationwide distribution**:
- Stronger indicator of manufacturing defect
- Better for class action potential
- **Strategy**: Pursue nationwide class action

---

## API Access (For Technical Integration)

### Endpoint: POST `/api/query`

**Request**:
```json
{
  "query": "My 2021 Honda Accord has transmission problems",
  "conversation_id": null
}
```

**Response**:
```json
{
  "response": "Based on my analysis...",
  "conversation_id": "abc-123-def",
  "messages": [...]
}
```

### Follow-up Query

Use the `conversation_id` from the first response:
```json
{
  "query": "What about 2020 models?",
  "conversation_id": "abc-123-def"
}
```

### Streaming Responses

For real-time responses, use:
**POST** `/api/query/stream`

This streams responses as they're generated (Server-Sent Events).

---

## Quick Reference Card

### Decision Matrix

| Case Strength | Complaints | Severity | Recalls | Action |
|--------------|-----------|----------|---------|--------|
| 70-100 | 50+ | High | Yes | **Pursue aggressively** |
| 40-69 | 20-49 | Moderate | Maybe | **Worth investigating** |
| 20-39 | 5-19 | Low | No | **Consider if severity high** |
| 0-19 | <5 | Minimal | No | **May not be viable** |

### Common Queries

1. **Initial Assessment**: `"My [YEAR] [MAKE] [MODEL] has [PROBLEM]"`
2. **VIN Lookup**: `"Look up defects for VIN [VIN]"`
3. **Similar Cases**: `"Find complaints about [SYMPTOM] in [MAKE] [MODEL]"`
4. **Geography**: `"Show geographic distribution of [PROBLEM] for [YEAR] [MAKE] [MODEL]"`
5. **Trends**: `"Show complaint trends for [YEAR] [MAKE] [MODEL] [PROBLEM]"`
6. **Case Strength**: `"What's the case strength for [PROBLEM] in [YEAR] [MAKE] [MODEL]?"`

### Key Metrics

- **Case Strength 70+**: Strong case
- **50+ Complaints**: Good for class action
- **Recalls Present**: Manufacturer acknowledgment
- **Nationwide Distribution**: Better for class action
- **Increasing Trend**: Emerging problem (good for case)

---

## Support

For questions or issues:
1. Review this guide
2. Try different query patterns
3. Use follow-up questions to refine results
4. Check the technical documentation (USER_GUIDE.md) for API details

---

**Version**: 1.0.0  
**Last Updated**: 2024
