# n8n Workflow Best Practices

Production-ready patterns and anti-patterns learned from deploying enterprise automation workflows.

---

## Architecture Principles

### 1. Single Responsibility Workflows

**Good:**
```
workflow: lead-enrichment
  → Does one thing: enriches leads
  → Clear input/output contract
  → Reusable by other workflows
```

**Bad:**
```
workflow: kitchen-sink
  → Enriches leads
  → Sends emails
  → Updates CRM
  → Generates reports
  → Too complex, hard to debug
```

**Guideline:** If a workflow has >25 nodes, consider splitting it.

### 2. Error-First Design

Always design for failure modes BEFORE success paths.

```javascript
// Good: Explicit error handling
try {
  const result = await enrichLead(data);
  if (!result.email_valid) {
    // Handle invalid email
    return sendToManualReview(result);
  }
  return processValidLead(result);
} catch (error) {
  // Log, alert, and gracefully degrade
  await logError(error);
  await notifyOps(error);
  return fallbackBehavior();
}
```

### 3. Idempotency

Workflows should produce the same result when run multiple times with the same input.

**Implement:**
- Check if record exists before creating
- Use upsert operations (update or insert)
- Add unique constraint keys
- Store processing timestamps

**Example:**
```javascript
// Check before creating
const existing = await db.query(
  'SELECT id FROM leads WHERE email = $1',
  [email]
);

if (existing.length > 0) {
  // Update existing record
  await db.query('UPDATE leads SET ... WHERE email = $1', [email]);
} else {
  // Create new record
  await db.query('INSERT INTO leads ...', [...]);
}
```

---

## Node Configuration

### HTTP Request Nodes

**Always Set:**
- Timeout (10-30 seconds)
- Retry on fail (3 attempts)
- Retry interval (exponential backoff)
- Ignore SSL issues (only in dev!)

```json
{
  "timeout": 15000,
  "retry": {
    "enabled": true,
    "maxTries": 3,
    "waitBetween": 1000
  }
}
```

**Authentication Best Practices:**
- Use credential store, never hardcode
- Rotate keys regularly
- Use shortest-lived tokens possible
- Implement token refresh logic

### Code Nodes

**Performance Tips:**
```javascript
// BAD: Processing items one at a time
for (const item of items) {
  await processItem(item); // Serial, slow
}

// GOOD: Process in parallel
await Promise.all(
  items.map(item => processItem(item))
);

// BETTER: Process in batches
const batchSize = 10;
for (let i = 0; i < items.length; i += batchSize) {
  const batch = items.slice(i, i + batchSize);
  await Promise.all(batch.map(processItem));
}
```

**Error Handling:**
```javascript
// Always wrap in try-catch
try {
  const result = JSON.parse(data);
  return { json: result };
} catch (error) {
  // Log detailed error info
  console.error('Parse error:', {
    error: error.message,
    data: data.substring(0, 100),
    timestamp: new Date().toISOString()
  });
  
  // Return error item for downstream handling
  return {
    json: { error: true, message: error.message }
  };
}
```

### IF Nodes

**Keep Logic Simple:**

```
BAD: IF node with 5+ conditions
  ├─ Complex nested logic
  └─ Hard to understand

GOOD: Multiple IF nodes in sequence
  ├─ IF: Email valid?
  ├─ IF: Score > 70?
  └─ IF: Priority industry?
     Each node clear purpose
```

**Tip:** If you need complex routing, use a Switch node or Code node with clear comments.

---

## Data Handling

### 1. Input Validation

**Always validate at workflow entry:**

```javascript
// Required fields check
const required = ['email', 'name', 'company'];
const missing = required.filter(field => !$json[field]);

if (missing.length > 0) {
  throw new Error(`Missing required fields: ${missing.join(', ')}`);
}

// Type validation
if (typeof $json.email !== 'string') {
  throw new Error('Email must be a string');
}

// Format validation
const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
if (!emailRegex.test($json.email)) {
  throw new Error('Invalid email format');
}
```

### 2. Data Transformation

**Use Set nodes for simple transforms, Code nodes for complex:**

```javascript
// Simple: Use Set node with expressions
// Complex: Use Code node with clear structure

// Example: Standardizing data
const standardized = {
  // Normalize names
  name: $json.name.trim().toLowerCase(),
  
  // Parse and validate emails
  email: $json.email.trim().toLowerCase(),
  
  // Handle missing optional fields
  phone: $json.phone || null,
  
  // Type conversions
  age: parseInt($json.age, 10) || 0,
  
  // Date standardization
  created_at: new Date().toISOString(),
  
  // Computed fields
  full_name: `${$json.first_name} ${$json.last_name}`.trim()
};

return { json: standardized };
```

### 3. Null/Undefined Handling

```javascript
// Always provide defaults
const value = $json.optional_field || 'default';
const number = parseInt($json.count) || 0;
const array = $json.items || [];

// Safe property access
const city = $json.address?.city ?? 'Unknown';

// Nullish coalescing for 0 and false
const count = $json.count ?? 0; // Preserves 0
const isActive = $json.active ?? true; // Preserves false
```

---

## AI Integration Patterns

### 1. Prompt Engineering

**Structured Prompts:**

```javascript
const prompt = `
You are a ${role}.

CONTEXT:
${JSON.stringify(context, null, 2)}

TASK:
${taskDescription}

CONSTRAINTS:
- ${constraint1}
- ${constraint2}

OUTPUT FORMAT:
${formatSpecification}

EXAMPLE:
${exampleOutput}
`.trim();
```

**Key Principles:**
- Be specific about role and context
- Provide clear output format (preferably JSON)
- Include examples when possible
- Set constraints to prevent hallucination
- Use temperature 0.3-0.5 for consistent results

### 2. Response Validation

```javascript
// Never trust AI output directly
const aiResponse = await callAI(prompt);

// Parse and validate
let parsed;
try {
  // Remove markdown code fences if present
  const cleaned = aiResponse.replace(/```json\n?|\n?```/g, '');
  parsed = JSON.parse(cleaned);
} catch (error) {
  console.error('AI returned invalid JSON:', aiResponse);
  // Fallback or retry
  return defaultResponse;
}

// Validate schema
if (!parsed.score || typeof parsed.score !== 'number') {
  console.error('Invalid AI response schema:', parsed);
  return defaultResponse;
}

// Range validation
if (parsed.score < 0 || parsed.score > 100) {
  console.warn('Score out of range:', parsed.score);
  parsed.score = Math.max(0, Math.min(100, parsed.score));
}

return parsed;
```

### 3. Cost Management

```javascript
// Track token usage
const estimatedTokens = Math.ceil(prompt.length / 4);
const maxTokens = 500;

if (estimatedTokens > 3000) {
  console.warn('Prompt too long, truncating...');
  prompt = prompt.substring(0, 12000); // ~3000 tokens
}

// Cache responses when possible
const cacheKey = `ai_${hashPrompt(prompt)}`;
const cached = await cache.get(cacheKey);

if (cached) return cached;

const response = await callAI(prompt, { maxTokens });
await cache.set(cacheKey, response, 3600); // 1 hour cache

return response;
```

---

## API Best Practices

### Rate Limiting

```javascript
// Respect API limits
const rateLimiter = {
  maxRequests: 50,
  perInterval: 60000, // 1 minute
  queue: []
};

async function makeRequest(url, options) {
  // Check rate limit
  const now = Date.now();
  const recentRequests = rateLimiter.queue.filter(
    time => now - time < rateLimiter.perInterval
  );
  
  if (recentRequests.length >= rateLimiter.maxRequests) {
    // Wait until oldest request expires
    const oldestRequest = Math.min(...recentRequests);
    const waitTime = rateLimiter.perInterval - (now - oldestRequest);
    await sleep(waitTime);
  }
  
  // Make request
  rateLimiter.queue.push(now);
  return await fetch(url, options);
}
```

### Retry Logic

```javascript
async function fetchWithRetry(url, options = {}, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      const response = await fetch(url, options);
      
      // Success
      if (response.ok) return await response.json();
      
      // Don't retry client errors (4xx)
      if (response.status >= 400 && response.status < 500) {
        throw new Error(`Client error: ${response.status}`);
      }
      
      // Retry server errors (5xx)
      console.warn(`Request failed (${response.status}), retry ${i + 1}/${maxRetries}`);
      
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      
      // Exponential backoff: 1s, 2s, 4s
      const delay = Math.pow(2, i) * 1000;
      await sleep(delay);
    }
  }
}
```

---

## Security

### 1. Input Sanitization

```javascript
// Never trust user input
function sanitizeInput(input) {
  if (typeof input !== 'string') return '';
  
  return input
    .trim()
    .replace(/[<>]/g, '') // Remove HTML tags
    .replace(/javascript:/gi, '') // Remove JS protocol
    .substring(0, 1000); // Limit length
}

// SQL injection prevention
// BAD:
const query = `SELECT * FROM users WHERE email = '${email}'`;

// GOOD: Use parameterized queries
const query = 'SELECT * FROM users WHERE email = $1';
const result = await db.query(query, [email]);
```

### 2. Webhook Security

```javascript
// Verify webhook signatures
function verifyWebhookSignature(payload, signature, secret) {
  const hmac = crypto.createHmac('sha256', secret);
  const computed = hmac.update(payload).digest('hex');
  return crypto.timingSafeEqual(
    Buffer.from(signature),
    Buffer.from(computed)
  );
}

// Implement in webhook node
if (!verifyWebhookSignature(body, headers['x-signature'], WEBHOOK_SECRET)) {
  return {
    statusCode: 401,
    body: { error: 'Invalid signature' }
  };
}
```

### 3. Secrets Management

**Never:**
- Hardcode API keys in workflows
- Store secrets in workflow JSON
- Log sensitive data
- Expose secrets in error messages

**Always:**
- Use n8n credential store
- Use environment variables
- Rotate keys regularly
- Audit access logs

---

## Performance Optimization

### 1. Parallel Processing

```javascript
// Process independent tasks in parallel
const [emailResult, companyResult, enrichmentResult] = await Promise.all([
  verifyEmail(email),
  getCompanyData(domain),
  enrichFromAPI(data)
]);
```

### 2. Caching Strategy

```javascript
// Cache expensive operations
const CACHE_TTL = {
  email_verification: 7 * 24 * 60 * 60, // 7 days
  company_data: 30 * 24 * 60 * 60,      // 30 days
  ai_analysis: 60 * 60                  // 1 hour
};

async function getCachedOrFetch(key, fetchFn, ttl) {
  const cached = await cache.get(key);
  if (cached) return JSON.parse(cached);
  
  const fresh = await fetchFn();
  await cache.set(key, JSON.stringify(fresh), ttl);
  return fresh;
}
```

### 3. Database Queries

```sql
-- Create indexes for frequently queried fields
CREATE INDEX idx_leads_email ON leads(email);
CREATE INDEX idx_leads_created ON leads(created_at);
CREATE INDEX idx_leads_score ON leads(ai_score);

-- Use EXPLAIN ANALYZE to optimize queries
EXPLAIN ANALYZE
SELECT * FROM leads 
WHERE ai_score > 70 
  AND created_at > NOW() - INTERVAL '7 days'
ORDER BY created_at DESC
LIMIT 100;
```

---

## Monitoring & Debugging

### 1. Logging Strategy

```javascript
// Structured logging
const log = {
  level: 'info',
  timestamp: new Date().toISOString(),
  workflow: 'lead-enrichment',
  execution_id: $execution.id,
  event: 'api_call',
  details: {
    api: 'hunter.io',
    endpoint: '/verify',
    status: 200,
    duration_ms: 234
  }
};

console.log(JSON.stringify(log));
```

### 2. Error Tracking

```javascript
// Send errors to monitoring service
async function trackError(error, context) {
  const errorData = {
    message: error.message,
    stack: error.stack,
    workflow: context.workflow,
    node: context.node,
    input: context.input,
    timestamp: new Date().toISOString()
  };
  
  // Send to Sentry, Datadog, etc.
  await fetch(ERROR_TRACKING_URL, {
    method: 'POST',
    body: JSON.stringify(errorData)
  });
  
  // Also alert Slack for critical errors
  if (context.critical) {
    await slackAlert('🚨 Critical Error', errorData);
  }
}
```

### 3. Performance Metrics

```javascript
// Track execution metrics
const startTime = Date.now();

try {
  // Do work
  const result = await expensiveOperation();
  
  const metrics = {
    workflow: 'lead-enrichment',
    duration_ms: Date.now() - startTime,
    success: true,
    cost: calculateCost(result)
  };
  
  await recordMetrics(metrics);
  return result;
  
} catch (error) {
  const metrics = {
    workflow: 'lead-enrichment',
    duration_ms: Date.now() - startTime,
    success: false,
    error: error.message
  };
  
  await recordMetrics(metrics);
  throw error;
}
```

---

## Testing

### Unit Testing Approach

```javascript
// Test individual workflow functions
describe('Lead Scoring', () => {
  test('scores high for VP with budget', () => {
    const lead = {
      job_title: 'VP of Engineering',
      message: 'Budget approved for $50k solution',
      company_size: 250
    };
    
    const score = calculateScore(lead);
    expect(score).toBeGreaterThan(70);
  });
  
  test('scores low for intern inquiry', () => {
    const lead = {
      job_title: 'Marketing Intern',
      message: 'Just browsing',
      company_size: 10
    };
    
    const score = calculateScore(lead);
    expect(score).toBeLessThan(40);
  });
});
```

### Integration Testing

```javascript
// Test full workflow with mock APIs
test('Lead enrichment workflow', async () => {
  // Mock API responses
  nock('https://api.hunter.io')
    .get('/v2/email-verifier')
    .query(true)
    .reply(200, { data: { result: 'deliverable', score: 95 } });
  
  nock('https://company.clearbit.com')
    .get('/v2/companies/find')
    .query(true)
    .reply(200, { name: 'Test Corp', metrics: { employees: 250 } });
  
  // Execute workflow
  const result = await executeWorkflow('lead-enrichment', testData);
  
  // Assert results
  expect(result.email_valid).toBe(true);
  expect(result.ai_score).toBeGreaterThan(0);
});
```

---

## Documentation Standards

### Workflow Documentation Template

```markdown
# Workflow Name

## Purpose
One sentence description of what this workflow does.

## Trigger
How this workflow starts (webhook, schedule, manual)

## Inputs
- Field 1: Description and type
- Field 2: Description and type

## Outputs
- What data is produced
- Where it goes (database, API, notification)

## Dependencies
- External APIs used
- Required credentials
- Database schemas

## Error Handling
- What errors can occur
- How they're handled
- Fallback behavior

## Monitoring
- Key metrics tracked
- Alert conditions
- Success criteria

## Cost
- API costs per execution
- Expected monthly cost at scale
```

---

## Deployment Checklist

Before deploying to production:

- [ ] All credentials configured in n8n credential store
- [ ] Error handling implemented for all external calls
- [ ] Webhook signature verification enabled
- [ ] Rate limiting configured for APIs
- [ ] Database indexes created
- [ ] Monitoring alerts set up
- [ ] Cost tracking enabled
- [ ] Documentation complete
- [ ] Tested with production-like data volume
- [ ] Team trained on workflow operation
- [ ] Rollback plan documented
- [ ] 24-hour support coverage arranged

---

## Common Anti-Patterns

### ❌ Avoid These

1. **God Workflow** - One massive workflow doing everything
2. **Magic Numbers** - Hardcoded values without explanation
3. **Silent Failures** - Errors caught but not logged
4. **Blocking Operations** - Sequential when could be parallel
5. **Missing Timeouts** - API calls without timeout limits
6. **Credential Leaks** - Logging sensitive data
7. **No Validation** - Trusting all input data
8. **Inefficient Loops** - N+1 query problems
9. **Stale Cache** - Cached data never expires
10. **No Monitoring** - Can't tell if workflow is healthy

---

## Resources

### Official Documentation
- n8n Docs: https://docs.n8n.io
- n8n Community: https://community.n8n.io

### Performance
- Node.js Best Practices: https://github.com/goldbergyoni/nodebestpractices

### Security
- OWASP API Security: https://owasp.org/www-project-api-security/

### Monitoring
- Structured Logging: https://www.datadoghq.com/knowledge-center/structured-logging/

---

**Remember:** Production workflows are living systems. Continuously monitor, measure, and improve based on real-world usage.
