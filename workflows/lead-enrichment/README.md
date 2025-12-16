# AI-Powered Lead Enrichment Pipeline

## Overview

Automated lead qualification system that enriches incoming leads with company data, validates contact information, and scores lead quality using AI analysis. Reduces manual qualification time by 75%.

![Workflow Screenshot](screenshots/workflow-overview.png)

---

## Business Problem

**Before:**
- Sales team manually researched each lead (20-30 min per lead)
- Inconsistent lead scoring criteria
- Missed high-value leads due to manual delays
- No systematic enrichment process

**After:**
- Automated enrichment in <60 seconds
- Consistent AI-powered scoring (0-100)
- Real-time lead prioritization
- 95% data accuracy with email verification

---

## Workflow Architecture

### Trigger
- **Webhook** - Receives lead data from web forms, landing pages, or CRM
- Validates required fields (name, email, company)
- Returns immediate acknowledgment to source

### Processing Steps

1. **Email Verification** (Hunter.io API)
   - Validates email deliverability
   - Checks domain MX records
   - Assigns confidence score

2. **Company Enrichment** (Clearbit API)
   - Retrieves company size, industry, funding
   - Gets social media profiles
   - Identifies decision-maker roles

3. **AI Lead Scoring** (OpenAI GPT-4)
   - Analyzes company fit (ICP matching)
   - Evaluates lead intent signals
   - Generates personalized outreach suggestions

4. **Data Storage & Routing**
   - Saves enriched data to CRM
   - Routes high-score leads (>70) to sales immediately
   - Sends low-score leads (<40) to nurture campaign

5. **Team Notification** (Slack)
   - Posts hot leads to #sales channel
   - Includes AI summary and next steps

---

## Technical Implementation

### Tech Stack
- **n8n**: Workflow orchestration
- **OpenAI GPT-4**: Lead analysis and scoring
- **Hunter.io**: Email verification
- **Clearbit**: Company data enrichment
- **Slack**: Team notifications
- **Airtable/PostgreSQL**: Data storage

### Key Nodes
- `Webhook` - Lead intake
- `HTTP Request` (3x) - API integrations
- `OpenAI` - Custom lead scoring
- `Code` - Data transformation & logic
- `Slack` - Notifications
- `Set` - Data mapping
- `IF` - Conditional routing

---

## AI Prompt Engineering

### Lead Scoring Prompt

```javascript
You are a B2B lead qualification expert. Analyze this lead and provide a score (0-100).

LEAD DATA:
- Company: {{$json.company_name}}
- Industry: {{$json.industry}}
- Company Size: {{$json.employee_count}} employees
- Revenue: {{$json.annual_revenue}}
- Lead Role: {{$json.job_title}}
- Message: {{$json.lead_message}}

IDEAL CUSTOMER PROFILE:
- Industry: SaaS, Technology, Professional Services
- Company Size: 50-500 employees
- Revenue: $5M-$50M annually
- Decision Maker: C-level, VP, Director

SCORING CRITERIA:
1. Company Fit (0-40 points)
   - Industry match
   - Size within target range
   - Revenue indicators

2. Lead Quality (0-30 points)
   - Decision-making authority
   - Budget signals
   - Timeline urgency

3. Intent Signals (0-30 points)
   - Message specificity
   - Problem awareness
   - Solution evaluation stage

Respond in JSON format:
{
  "score": <number 0-100>,
  "reasoning": "<brief explanation>",
  "key_signals": ["signal1", "signal2"],
  "recommended_action": "<immediate follow-up|nurture|disqualify>",
  "personalization_angle": "<suggested approach>"
}
```

### Prompt Strategy
- **Structured output**: Forces JSON for easy parsing
- **Context provided**: ICP definition included
- **Clear rubric**: Scoring breakdown prevents hallucination
- **Actionable output**: Includes next steps for sales team

---

## Configuration

### Required API Keys

```bash
# .env file
OPENAI_API_KEY=sk-proj-xxxxx
HUNTER_API_KEY=xxxxx
CLEARBIT_API_KEY=sk_xxxxx
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxxxx
```

### Webhook Setup

**Endpoint**: `https://your-n8n-instance.com/webhook/lead-enrichment`

**Expected Payload**:
```json
{
  "name": "John Smith",
  "email": "john@example.com",
  "company": "Acme Corp",
  "job_title": "VP of Sales",
  "message": "Looking for automation solution...",
  "source": "website_form"
}
```

---

## Production Metrics

| Metric | Value |
|--------|-------|
| Monthly Executions | 200+ leads |
| Average Processing Time | 45 seconds |
| Email Verification Rate | 95% valid |
| API Success Rate | 99.2% |
| Error Rate | 0.8% (mainly API timeouts) |
| Cost Per Lead | $0.23 |

### Performance Breakdown
- Hunter.io verification: 2-5s
- Clearbit enrichment: 10-15s
- OpenAI scoring: 15-20s
- Database writes: 3-5s
- Slack notification: 1-2s

---

## Error Handling

### Implemented Strategies

1. **API Failures**
   - Retry with exponential backoff (3 attempts)
   - Fallback to partial enrichment if one API fails
   - Manual review queue for critical errors

2. **Data Validation**
   - Schema validation on webhook input
   - Required field checks before processing
   - Email format validation with regex

3. **Rate Limiting**
   - Respects API rate limits (Hunter: 50/min)
   - Queue system for burst traffic
   - Graceful degradation under load

4. **Monitoring**
   - Error logs to Slack #ops channel
   - Daily summary reports
   - Cost tracking per execution

---

## Setup Guide

### Step 1: Import Workflow
1. Download `workflow.json` from this directory
2. Open n8n → Import from File
3. Select the JSON file

### Step 2: Configure Credentials
1. Add OpenAI credentials (API key)
2. Add Hunter.io credentials
3. Add Clearbit credentials
4. Add Slack webhook URL
5. Configure database connection

### Step 3: Test
1. Use test webhook payload (see `test-data.json`)
2. Verify each node executes successfully
3. Check Slack notification appears
4. Confirm data saved to database

### Step 4: Activate
1. Activate workflow in n8n
2. Update webhook URL in your form/CRM
3. Monitor first 10 leads closely

---

## Customization Options

### Adjust Scoring Weights
Modify the GPT-4 prompt to change ICP criteria:
- Change industry preferences
- Adjust company size ranges
- Update decision-maker titles

### Add Data Sources
Integrate additional enrichment APIs:
- LinkedIn Sales Navigator
- ZoomInfo
- Apollo.io

### Routing Logic
Customize lead routing based on score:
- >80: Immediate sales call
- 60-79: Sales email within 24h
- 40-59: Add to nurture campaign
- <40: Disqualify or long-term nurture

---

## Troubleshooting

### Common Issues

**Problem**: Email verification fails  
**Solution**: Check Hunter.io API quota and key validity

**Problem**: OpenAI timeout  
**Solution**: Reduce prompt length or increase timeout setting

**Problem**: Clearbit returns no data  
**Solution**: Implement fallback to company website scraping

**Problem**: High costs  
**Solution**: Cache enrichment data for 30 days, skip re-enrichment

---

## Future Enhancements

- [ ] Add LinkedIn profile enrichment
- [ ] Implement lead deduplication logic
- [ ] Create dashboard for scoring analytics
- [ ] A/B test different AI prompts
- [ ] Add phone number validation
- [ ] Integrate with HubSpot/Salesforce native APIs

---

## Cost Analysis

**Per Lead Breakdown:**
- OpenAI GPT-4: $0.15 (avg 3K tokens)
- Hunter.io: $0.04
- Clearbit: $0.03
- Infrastructure: $0.01
- **Total**: ~$0.23 per enriched lead

**Monthly Estimate (200 leads):**
- Total cost: $46
- Time saved: 100 hours (vs manual)
- Cost savings: $2,500+ in labor

---

## Files in This Directory

- `README.md` - This file
- `workflow.json` - n8n workflow export
- `screenshots/workflow-overview.png` - Full workflow visualization
- `screenshots/ai-scoring-node.png` - GPT-4 configuration
- `test-data.json` - Sample webhook payloads
- `setup-guide.md` - Detailed installation steps

---

## Support

For questions or issues with this workflow:
- 📧 Email: frank@cloudcats.tech
- 💬 Response time: <24 hours on workdays
- 🔧 Available for customization projects
