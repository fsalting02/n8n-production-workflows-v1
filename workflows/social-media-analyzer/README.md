# Social Media Content Performance Analyzer

## Overview

Automated marketing intelligence system that aggregates performance data from Meta (Facebook/Instagram) and Google Ads, analyzes trends with AI, and delivers actionable insights to the marketing team via Slack. Reduces manual reporting time by 90%.

![Workflow Screenshot](screenshots/workflow-overview.png)

---

## Business Problem

**Before:**
- Marketing team spent 10+ hours/week on manual reporting
- Data scattered across multiple platforms
- Insights delayed by 24-48 hours
- No proactive anomaly detection
- Inconsistent analysis methodology

**After:**
- Automated daily reports delivered at 9 AM
- Unified view across all marketing channels
- Real-time anomaly detection and alerts
- AI-powered recommendations for optimization
- Consistent, data-driven insights

---

## Workflow Architecture

### Trigger
- **Schedule** - Runs daily at 8:00 AM EET
- Can also be triggered manually via webhook for on-demand reports

### Data Collection (Parallel)

1. **Meta Graph API**
   - Fetch ad campaign performance (reach, engagement, spend)
   - Get post analytics (likes, shares, comments)
   - Retrieve audience insights
   - Time range: Last 7 days

2. **Google Ads API**
   - Pull campaign metrics (clicks, impressions, conversions)
   - Get cost data and ROAS
   - Analyze search terms performance
   - Time range: Last 7 days

3. **Historical Database Query**
   - Retrieve previous week's metrics for comparison
   - Calculate trend percentages
   - Identify anomalies from historical patterns

### AI Analysis

**Claude AI Processing:**
- Multi-metric trend analysis
- Performance correlation discovery
- Budget allocation recommendations
- Campaign optimization suggestions
- Executive summary generation

### Delivery

1. **Slack Report** - Posts to #marketing channel with:
   - Executive summary
   - Key metric changes
   - Top performers and underperformers
   - AI recommendations
   - Visual charts (via Chart.js)

2. **Database Storage** - Archives:
   - Raw metrics for historical analysis
   - AI insights for pattern tracking
   - Recommendation follow-up tracking

---

## Technical Implementation

### Tech Stack
- **n8n**: Orchestration and scheduling
- **Meta Graph API**: Facebook/Instagram data
- **Google Ads API**: Google advertising data
- **Claude AI**: Performance analysis and recommendations
- **PostgreSQL**: Metrics storage and trend analysis
- **Slack API**: Team notifications with rich formatting

### Key Nodes
- `Schedule Trigger` - Daily execution at 8 AM
- `HTTP Request` (4x) - API data collection
- `PostgreSQL` (2x) - Historical data retrieval and storage
- `Code` (3x) - Data transformation and aggregation
- `Claude AI` - Intelligent analysis
- `Slack` - Formatted report delivery

---

## AI Prompt Engineering

### Performance Analysis Prompt

```javascript
You are a digital marketing analyst specializing in Meta and Google Ads campaigns.

CURRENT PERFORMANCE DATA (Last 7 Days):
{{JSON.stringify($json.current_metrics, null, 2)}}

PREVIOUS PERIOD COMPARISON (7 Days Prior):
{{JSON.stringify($json.previous_metrics, null, 2)}}

ANALYZE THE FOLLOWING:

1. **Top 3 Key Insights**
   - Most significant performance changes
   - Unexpected trends or patterns
   - Cross-platform correlations

2. **Campaign Performance Ranking**
   - Best performing campaigns (by ROAS and engagement)
   - Underperforming campaigns requiring attention
   - Campaigns showing momentum (improving trends)

3. **Budget Optimization Recommendations**
   - Campaigns to increase budget (with expected impact)
   - Campaigns to reduce/pause (with reasoning)
   - Budget reallocation suggestions with amounts

4. **Action Items**
   - Immediate fixes needed (within 24 hours)
   - A/B tests to run this week
   - Content/creative adjustments to make

5. **Executive Summary**
   - One paragraph overview for leadership
   - Overall spend efficiency assessment
   - Key metric changes as percentages

Respond in JSON format:
{
  "executive_summary": "string",
  "key_insights": [
    {"insight": "string", "impact": "high|medium|low", "metric_change": "string"}
  ],
  "top_campaigns": [
    {"name": "string", "reason": "string", "performance_score": 0-100}
  ],
  "underperforming_campaigns": [
    {"name": "string", "issue": "string", "recommended_action": "string"}
  ],
  "budget_recommendations": [
    {
      "campaign": "string",
      "action": "increase|decrease|pause",
      "current_budget": "number",
      "suggested_budget": "number",
      "expected_impact": "string"
    }
  ],
  "action_items": [
    {"priority": "high|medium|low", "action": "string", "timeframe": "string"}
  ],
  "overall_health_score": 0-100,
  "spend_efficiency_rating": "excellent|good|fair|poor"
}
```

### Prompt Strategy
- **Context-rich**: Provides both current and historical data
- **Structured analysis**: Clear sections prevent rambling
- **Actionable output**: Forces specific recommendations with numbers
- **Prioritization**: Requires urgency assessment for actions
- **Executive-friendly**: Includes non-technical summary

---

## Configuration

### Required API Keys

```bash
# .env file
META_ACCESS_TOKEN=EAAG...
META_APP_ID=123456789
META_APP_SECRET=xxxxx

GOOGLE_ADS_CLIENT_ID=xxxxx.apps.googleusercontent.com
GOOGLE_ADS_CLIENT_SECRET=xxxxx
GOOGLE_ADS_REFRESH_TOKEN=xxxxx
GOOGLE_ADS_DEVELOPER_TOKEN=xxxxx
GOOGLE_ADS_CUSTOMER_ID=123-456-7890

ANTHROPIC_API_KEY=sk-ant-xxxxx

SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxxxx
SLACK_BOT_TOKEN=xoxb-xxxxx

DATABASE_URL=postgresql://user:pass@localhost:5432/marketing_db
```

### Meta Graph API Setup

**Permissions Required:**
- `ads_read`
- `pages_read_engagement`
- `read_insights`

**Endpoint Examples:**
```
GET /v18.0/act_{ad_account_id}/insights
GET /v18.0/{page_id}/posts
GET /v18.0/{ad_id}/insights
```

### Google Ads API Setup

**Authentication:** OAuth 2.0  
**API Version:** v15  
**Required Access:** Read-only for reporting

---

## Production Metrics

| Metric | Value |
|--------|-------|
| Daily Executions | 1 (scheduled) |
| Avg Processing Time | 3-4 minutes |
| Data Points Collected | 500+ per run |
| API Success Rate | 99.5% |
| Alert Accuracy | 94% (validated manually) |
| Cost Per Report | $0.18 |

### Performance Breakdown
- Meta API calls: 30-45s
- Google Ads API: 25-35s
- Database queries: 10-15s
- AI analysis: 60-90s
- Slack formatting: 5-10s

---

## Error Handling

### Implemented Strategies

1. **API Rate Limits**
   - Respects platform-specific limits
   - Implements exponential backoff
   - Queues requests if necessary
   - Fallback to cached data if API unavailable

2. **Data Validation**
   - Checks for missing metrics
   - Validates numeric ranges
   - Handles timezone conversions
   - Sanitizes currency formatting

3. **Partial Failures**
   - Continues with available data if one platform fails
   - Clearly marks missing data sources in report
   - Logs failures for investigation

4. **Monitoring**
   - Sends error alerts to #ops channel
   - Tracks API response times
   - Monitors cost per execution
   - Daily health check summary

---

## Sample Output (Slack Report)

```
📊 Daily Marketing Performance Report
Generated: January 15, 2025 at 8:05 AM EET

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 EXECUTIVE SUMMARY

Overall spend efficiency is GOOD with a 3.2x average ROAS across all campaigns. 
Facebook campaigns show strong momentum (+22% engagement), while Google Ads 
experienced a 15% drop in CTR requiring immediate attention.

Health Score: 78/100 ✅

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔑 KEY INSIGHTS

🔥 [HIGH IMPACT] Instagram Reels campaign achieved 45% higher engagement than 
static posts - recommend reallocating creative budget toward video content.

⚠️ [MEDIUM IMPACT] Google Search CPC increased 18% week-over-week, likely due 
to competitor activity. Consider defensive bidding strategy.

✅ [LOW IMPACT] Email nurture campaign click-through improved 8% after subject 
line optimization test.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏆 TOP PERFORMING CAMPAIGNS

1. Instagram Reels - Summer Collection (Score: 94/100)
   ROAS: 4.8x | Engagement: +45% | Spend: $1,250

2. Facebook Carousel - Product Showcase (Score: 88/100)
   ROAS: 3.9x | CTR: 2.8% | Conversions: +12%

3. Google Shopping - Premium Line (Score: 82/100)
   ROAS: 3.2x | Conversion Rate: 4.5%

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ NEEDS ATTENTION

❌ Google Display - Retargeting
   Issue: 65% drop in impressions, underdelivery suspected
   Action: Increase bids by 20% or refresh creative

❌ Facebook Lead Gen - Webinar Promotion
   Issue: $48 cost per lead (target: $25)
   Action: Pause and revise targeting parameters

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 BUDGET RECOMMENDATIONS

📈 INCREASE: Instagram Reels ($1,250 → $1,800)
   Expected: +44% reach, +$550 additional revenue

📉 DECREASE: Facebook Lead Gen ($900 → $400)
   Reason: Underperforming, reallocate to better campaigns

⏸️ PAUSE: Google Display Retargeting ($600 → $0)
   Reason: Delivery issues, investigate before reactivating

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ ACTION ITEMS

[HIGH] Increase Google Search bids by 15% for "premium" keywords (Today)
[HIGH] Refresh creative for Facebook Lead Gen campaign (Within 24h)
[MEDIUM] Launch A/B test: Video vs. Carousel on Instagram (This week)
[MEDIUM] Analyze competitor activity on Google Search (This week)
[LOW] Review audience overlap between Facebook campaigns (Next week)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 METRICS SUMMARY

Total Spend: $8,450 (-3% vs. last week)
Total Revenue: $27,040 (+8% vs. last week)
Average ROAS: 3.2x (↑ from 2.9x)
Total Impressions: 2.4M (+12%)
Average CTR: 1.8% (↓ from 2.1%)
Total Conversions: 534 (+15%)

View detailed dashboard: https://dashboard.example.com
```

---

## Setup Guide

### Step 1: API Authentication

**Meta:**
1. Create Facebook App at developers.facebook.com
2. Add Marketing API product
3. Generate access token with required permissions
4. Add ad account to app

**Google Ads:**
1. Enable Google Ads API in Google Cloud Console
2. Create OAuth 2.0 credentials
3. Get developer token from Google Ads account
4. Authorize app and obtain refresh token

### Step 2: Database Schema

```sql
CREATE TABLE marketing_metrics (
  id SERIAL PRIMARY KEY,
  date DATE NOT NULL,
  platform VARCHAR(50) NOT NULL,
  campaign_id VARCHAR(100),
  campaign_name VARCHAR(255),
  spend DECIMAL(10,2),
  impressions INTEGER,
  clicks INTEGER,
  conversions INTEGER,
  revenue DECIMAL(10,2),
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_metrics_date ON marketing_metrics(date);
CREATE INDEX idx_metrics_platform ON marketing_metrics(platform);
```

### Step 3: Import and Configure

1. Import `workflow.json` into n8n
2. Add all API credentials
3. Update Slack webhook URL
4. Configure database connection
5. Set schedule timezone to EET

### Step 4: Test

1. Run manually first time
2. Verify data collection from both platforms
3. Check AI analysis quality
4. Confirm Slack message formatting
5. Validate database writes

---

## Customization Options

### Add More Platforms
- LinkedIn Ads API
- TikTok Ads API
- Pinterest Ads API
- Twitter (X) Ads API

### Custom Metrics
Modify what gets tracked:
- Video view duration
- Form submission sources
- Phone call tracking
- Store visit attributions

### Report Scheduling
Change frequency or timing:
- Multiple times per day
- Weekly summaries
- Month-end reports
- Real-time anomaly alerts

### Recipient Targeting
- Send different reports to different teams
- Executive summary for leadership
- Detailed metrics for marketing ops
- Campaign-specific alerts to managers

---

## Advanced Features

### Anomaly Detection Algorithm

```javascript
// Detect unusual metric changes
function detectAnomalies(current, historical) {
  const mean = historical.reduce((a, b) => a + b, 0) / historical.length;
  const stdDev = Math.sqrt(
    historical.reduce((sq, n) => sq + Math.pow(n - mean, 2), 0) / historical.length
  );
  
  const zScore = (current - mean) / stdDev;
  
  if (Math.abs(zScore) > 2) {
    return {
      anomaly: true,
      severity: Math.abs(zScore) > 3 ? 'high' : 'medium',
      direction: zScore > 0 ? 'spike' : 'drop',
      deviation: ((current - mean) / mean * 100).toFixed(1) + '%'
    };
  }
  
  return { anomaly: false };
}
```

### Trend Prediction

Uses linear regression on historical data to predict next week's performance and set proactive alerts.

---

## Cost Analysis

**Per Report Breakdown:**
- Claude AI analysis: $0.12 (avg 8K tokens)
- Meta API: $0.00 (free tier)
- Google Ads API: $0.00 (free)
- Database: $0.05 (compute + storage)
- Infrastructure: $0.01
- **Total**: ~$0.18 per report

**Monthly Estimate (30 reports):**
- Total cost: $5.40
- Time saved: 40 hours (vs manual)
- Cost savings: $1,600+ in labor

---

## Troubleshooting

### Common Issues

**Problem**: Meta API returns empty data  
**Solution**: Check ad account access, verify token hasn't expired

**Problem**: Google Ads API quota exceeded  
**Solution**: Implement request caching, reduce data granularity

**Problem**: AI recommendations seem generic  
**Solution**: Enhance prompt with more context about business goals

**Problem**: Slack formatting broken  
**Solution**: Validate JSON structure, check for special characters

---

## Future Enhancements

- [ ] Add predictive budget optimizer (ML model)
- [ ] Implement automated campaign adjustments via API
- [ ] Create interactive Slack bot for Q&A
- [ ] Add competitor tracking and benchmarking
- [ ] Build custom dashboard with Chart.js
- [ ] Integrate with HubSpot for lead attribution

---

## Files in This Directory

- `README.md` - This file
- `workflow.json` - n8n workflow export
- `screenshots/workflow-overview.png` - Full workflow
- `screenshots/slack-report-example.png` - Sample output
- `database-schema.sql` - PostgreSQL table definitions
- `test-data.json` - Sample API responses

---

## Support

For questions or customization requests:
- 📧 Email: frank@cloudcats.tech
- 💬 Response time: <24 hours on workdays
- 🔧 Available for consulting on marketing automation
