# Quick Setup Guide

This guide helps you get these workflows running in your n8n instance within 30 minutes.

## Prerequisites

### 1. n8n Instance
- Cloud account at n8n.io (recommended for quick start)
- OR self-hosted n8n v1.0+ on Docker/Kubernetes
- At least 2GB RAM allocated

### 2. API Accounts
Create free/trial accounts for:
- **OpenAI** or **Anthropic** (for AI features)
- **Hunter.io** (lead enrichment)
- **Clearbit** (company data) - or use alternatives
- **Meta Developer** (Facebook/Instagram ads)
- **Google Ads** (if using advertising workflows)
- **Slack** workspace admin access

### 3. Database (Optional but Recommended)
- PostgreSQL 14+ for production usage
- Airtable as a quick alternative
- Supabase for free hosted PostgreSQL

---

## Fast Track Setup (15 Minutes)

### Step 1: Import Workflows (5 min)

1. **Log into n8n**
   - Cloud: https://app.n8n.io/
   - Self-hosted: http://localhost:5678/

2. **Import a Workflow**
   - Click "Add workflow" → "Import from File"
   - Select any `workflow.json` from this repository
   - Workflow appears in your workflow list

3. **Start with Lead Enrichment**
   - Easiest to set up
   - Requires fewer API integrations
   - Clear demonstration of AI + REST APIs

### Step 2: Add Credentials (10 min)

**For Lead Enrichment Workflow:**

1. **OpenAI Credentials**
   - Workflows → Settings → Credentials
   - Add "OpenAI Account"
   - Enter API key from platform.openai.com
   - Test connection

2. **Hunter.io API** (optional for demo)
   - Can be skipped initially
   - Use mock data for testing
   - Add later when ready for production

3. **Slack Webhook**
   - Go to api.slack.com/apps
   - Create new app → Incoming Webhooks
   - Activate and copy webhook URL
   - Add to n8n credentials

4. **Database** (use Airtable for quick start)
   - Create free Airtable base
   - Get API key from account settings
   - Add "Airtable" credentials in n8n

### Step 3: Test Run (2-3 min)

1. **Activate the Workflow**
   - Toggle switch to "Active"

2. **Send Test Webhook**
   ```bash
   curl -X POST https://your-n8n.app.n8n.cloud/webhook/lead-enrichment \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Test User",
       "email": "test@example.com",
       "company": "Example Corp",
       "job_title": "CEO",
       "message": "Interested in automation"
     }'
   ```

3. **Check Results**
   - View execution in n8n UI
   - Check Slack for notification
   - Verify data in Airtable/database

---

## Production Setup (Full Featured)

### Environment Variables

Create a `.env` file or set in n8n settings:

```bash
# AI Services
OPENAI_API_KEY=sk-proj-xxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxx

# Lead Enrichment
HUNTER_API_KEY=xxxxx
CLEARBIT_API_KEY=sk_xxxxx

# Marketing APIs
META_ACCESS_TOKEN=EAAG...
META_APP_ID=123456789
GOOGLE_ADS_CLIENT_ID=xxxxx
GOOGLE_ADS_REFRESH_TOKEN=xxxxx

# Communication
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxxxx
SLACK_BOT_TOKEN=xoxb-xxxxx

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/n8n_db
AIRTABLE_BASE_ID=appXXXXXXXXXX
AIRTABLE_API_KEY=keyXXXXXXXXXX
```

### Security Best Practices

1. **Never commit API keys to Git**
   - Use n8n's built-in credential system
   - Or environment variables
   - Enable encryption at rest

2. **Webhook Authentication**
   - Add signature verification
   - Use HTTPS only
   - Implement rate limiting

3. **Database Access**
   - Create read-only user for reporting
   - Use connection pooling
   - Enable SSL connections

4. **API Token Rotation**
   - Set calendar reminders
   - Use short-lived tokens when possible
   - Document refresh procedures

---

## Workflow Activation Checklist

Before deploying to production:

### Lead Enrichment Workflow
- [ ] OpenAI API key configured and tested
- [ ] Webhook URL documented and shared with form owners
- [ ] Slack notifications going to correct channel
- [ ] Database credentials working
- [ ] Test with 10 real leads
- [ ] Error handling verified
- [ ] Cost tracking enabled

### Social Media Analyzer
- [ ] Meta Graph API authenticated
- [ ] Google Ads API connected (if used)
- [ ] Claude AI credentials added
- [ ] Schedule set to correct timezone (EET)
- [ ] Database schema created
- [ ] Test run generates full report
- [ ] Slack formatting displays correctly

### Support Ticket Router
- [ ] Vector database (Pinecone/Qdrant) configured
- [ ] Ticket source webhook configured
- [ ] Classification model tested with samples
- [ ] Routing logic validated
- [ ] Slack notifications tested per priority
- [ ] Escalation procedures documented

---

## Common Setup Issues

### Issue: Webhook not triggering
**Solutions:**
- Check if workflow is Active
- Verify webhook path is correct
- Test with curl command first
- Check n8n logs for errors
- Ensure no firewall blocking

### Issue: API credentials fail
**Solutions:**
- Verify API key hasn't expired
- Check account has required permissions
- Test credentials outside n8n first
- Review API provider's status page
- Check rate limit hasn't been hit

### Issue: AI responses inconsistent
**Solutions:**
- Lower temperature setting (0.3-0.5)
- Add more context to prompt
- Implement response validation
- Use structured JSON output
- Add fallback logic for parsing errors

### Issue: Database connection timeout
**Solutions:**
- Increase connection timeout setting
- Use connection pooling
- Check database server capacity
- Verify network connectivity
- Consider read replicas for heavy queries

---

## Cost Optimization Tips

### 1. AI API Calls
- Cache AI responses for repeated queries
- Use cheaper models for simple tasks
- Batch process when possible
- Set max token limits
- Monitor usage dashboard

### 2. External API Calls
- Cache enrichment data (30-90 days)
- Use webhook triggers instead of polling
- Implement circuit breakers
- Batch API requests when supported
- Use free tiers strategically

### 3. Database Storage
- Archive old data (>90 days)
- Use appropriate data types
- Create proper indexes
- Implement data retention policies
- Consider cheaper storage tiers

### 4. n8n Execution Time
- Optimize Code nodes
- Use parallel processing
- Minimize waiting/polling
- Cache frequently accessed data
- Set execution timeouts

---

## Monitoring Setup

### 1. Basic Monitoring (Free)

**n8n Built-in:**
- Execution history in UI
- Error notifications via email
- Workflow statistics page

**Slack Alerts:**
- Send error details to #ops channel
- Daily execution summary
- Cost threshold warnings

### 2. Advanced Monitoring (Recommended)

**Application Monitoring:**
- Sentry for error tracking
- Datadog for infrastructure
- Grafana for custom dashboards

**Metrics to Track:**
- Execution success rate (target: >99%)
- Average execution time
- API error rates by provider
- Cost per execution
- Workflow queue length

### 3. Custom Health Checks

```javascript
// Add to workflow as final node
const healthCheck = {
  workflow: "lead-enrichment",
  status: "success",
  execution_time: executionTime,
  nodes_executed: executedNodeCount,
  api_calls_made: apiCallCount,
  cost_estimate: estimatedCost,
  timestamp: new Date().toISOString()
};

// Send to monitoring endpoint
await fetch('https://monitoring.example.com/health', {
  method: 'POST',
  body: JSON.stringify(healthCheck)
});
```

---

## Getting Help

### Documentation Resources
- **n8n Docs**: https://docs.n8n.io/
- **n8n Community**: https://community.n8n.io/
- **This Repository**: See individual workflow READMEs

### Support Options
1. **GitHub Issues**: Report bugs or request features
2. **Email**: frank@cloudcats.tech (24h response time)
3. **n8n Community**: Post questions with `#help` tag
4. **Slack** (if available): #n8n-workflows channel

### Before Asking for Help
Please include:
- n8n version number
- Workflow name and node causing issue
- Error message (full stack trace)
- Steps to reproduce
- What you've already tried

---

## Next Steps

### After First Workflow Running
1. ✅ Review execution logs
2. ✅ Set up proper monitoring
3. ✅ Document customizations
4. ✅ Train team on new automation
5. ✅ Plan next workflow to build

### Workflow Development Path
**Week 1:** Lead Enrichment (start simple)  
**Week 2:** Support Ticket Router (add complexity)  
**Week 3:** Social Media Analyzer (scheduled workflows)  
**Week 4:** Campaign Monitor (advanced logic)  
**Week 5:** Knowledge Base RAG (vector databases)

### Continuous Improvement
- Collect user feedback monthly
- Review AI prompt effectiveness
- Optimize slow workflows
- Add new data sources
- Enhance error handling
- Document edge cases

---

## Success Metrics

Track these KPIs to measure workflow impact:

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Time Saved | 50+ hours/month | Manual vs automated time |
| Error Rate | <1% | Failed executions / total |
| User Adoption | 80%+ team | Active users / total team |
| ROI | 10x in 6 months | Savings / cost |
| Response Time | <60 seconds | Avg execution time |

---

## Pro Tips

1. **Start Small**: Get one workflow perfect before scaling
2. **Version Control**: Export workflows regularly to Git
3. **Documentation**: Comment complex nodes thoroughly
4. **Testing**: Always test with real data before production
5. **Monitoring**: Set up alerts before going live
6. **Backups**: Keep workflow exports and database backups
7. **Team Training**: Document for teammates to understand
8. **Iterate**: Workflows improve with usage feedback

---

Happy Automating! 🚀

Questions? frank@cloudcats.tech
