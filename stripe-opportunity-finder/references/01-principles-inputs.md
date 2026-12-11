---
name: stripe-opportunity-finder
description: Discover and evaluate small or emerging products that appear to send traffic to Stripe Checkout, then investigate their users, complaints, competitive gaps, and product opportunities. Use when researching checkout.stripe.com referral domains from Similarweb exports or page data.
---

# Stripe Checkout Opportunity Finder

## 1. Purpose

Find overseas independent products, small SaaS products, and focused web tools that show a possible monetization signal through referrals to `checkout.stripe.com`.

The goal is **not to copy websites**. The goal is to use payment-page referral signals to discover products, understand their users, identify unmet needs, and propose low-cost experiments for an independent developer.

### Core workflow

```text
Similarweb: checkout.stripe.com
        |
        v
Incoming referrals / referring domains
        |
        v
Industry filtering
        |
        v
Small-site, growth, and newly observed signals
        |
        v
Candidate website screening
        |
        v
Product, pricing, and audience research
        |
        v
User complaints and unmet needs
        |
        v
Competitor and alternative analysis
        |
        v
Product opportunity hypotheses
        |
        v
Low-cost validation
        |
        v
MVP decision
```

### Critical interpretation rule

A referral to Stripe Checkout is only a **proxy signal** that a site may send users to a Stripe-hosted payment flow. It does not prove that a payment succeeded, nor does it reveal orders, conversion rate, MRR, profit, or the number of paying customers.

Do not equate:
- referring website visits with checkout visits;
- checkout visits with successful payments;
- referral traffic share with revenue share;
- referral traffic growth with revenue growth;
- Similarweb's `New` label with a newly founded company or newly launched product.

Some Stripe merchants use embedded or API-based payment flows and may not appear in this dataset. The dataset is not a complete list of Stripe merchants.

## 2. Inputs and sources

### Primary input

A Similarweb export (CSV/XLSX) or user-provided page data for:

`checkout.stripe.com` → Website Analysis → Referrals → Incoming Traffic.

Default research settings, when available:
- Date range: latest three complete months.
- Geography: Worldwide.
- Traffic type: All traffic.
- Direction: Incoming traffic.
- Industry: selected based on the research theme.

Record the actual date range and filters used. Never silently substitute dates or infer missing data.

### Similarweb fields to capture

Capture the following when available:

| Field | Meaning / use |
|---|---|
| `domain` | Referring domain |
| `industry` | Similarweb industry category |
| `global_rank` | Global rank of the referring site |
| `traffic_share` | Share of the destination site's referral traffic attributed to this domain |
| `referral_visits` | Referral visit estimate, if explicitly supplied |
| `change` | Change in referral traffic for the displayed period |
| `discovery_status` | Similarweb label such as New, if supplied |
| `trending_status` | Whether Similarweb identifies the site as trending |
| `date_range` | Reporting period |
| `geography` | Geography filter |
| `traffic_type` | Traffic type filter |
| `source` | Source/report name or URL |
| `collected_at` | Collection date |

Keep raw source values alongside normalized values. If a field is absent, leave it blank; do not fabricate it.

### Supporting sources

Use public sources to investigate candidates:
- Official product websites and pricing pages.
- Product Hunt.
- Hacker News.
- Reddit.
- X.
- G2 and other review sites.
- GitHub Issues and Discussions.
- Google search results.
- Public company/product launch announcements.
- TrustMRR or similar public revenue-estimation sources, with caveats.

Prefer original user posts, product documentation, pricing pages, and first-party statements. Treat estimated revenue databases as estimates, not audited financial statements.

## 3. Stage 1 — Discover candidate websites

### 3.1 Industry exploration

Start with the user's selected industry. For a developer-oriented search, prioritize:

**First priority**
- Programming and Developer Software.
- Graphics, Multimedia and Web Design.

**Second priority**
- Computers Electronics and Technology — Other.
- Video Games Consoles and Accessories.
- Education.
- Online Marketing.
- Social Networks and Online Communities.

Expand to other industries only when justified by the current research objective.

Industry labels are broad classifications, not proof of product relevance. Inspect the actual website.

### 3.2 Three discovery paths

Use three complementary paths:

**A. Smaller websites**
- Use global rank as a rough scale indicator.
- An initial exploration band may be ranks 50,000–1,000,000.
- This is a configurable heuristic, not a hard rule.
- Rank is not company age, revenue, or product quality.

**B. Trending websites**
- Look for positive referral-traffic change.
- Consider both percentage growth and absolute traffic scale.
- Prefer candidates that are not already dominant, mature brands.
- Check the site's own total traffic separately; the referral change is not total-site growth.

**C. Newly observed websites**
- Review domains marked `New`.
- Confirm whether the product itself is new using launch history, domain history, public posts, or other evidence.
- Treat `New` as a data-platform observation label only.

### 3.3 Candidate funnel

Use these as planning targets, not quotas:

```text
All available referring domains
          |
          v
Industry and relevance filtering
          |
          v
~100 initial candidates
          |
          v
Small / growing / newly observed review
          |
          v
~30 shortlisted candidates
          |
          v
~10 deeper product investigations
          |
          v
Up to 3 opportunity hypotheses
```

If the evidence does not support the target count, return fewer candidates. Never pad a report to meet a quota.

## 4. Stage 2 — Normalize and screen websites

### 4.1 Data normalization

- Normalize domains consistently (lowercase, remove URL paths and tracking parameters).
- Preserve the original domain string.
- Deduplicate exact domains.
- Do not automatically merge distinct subdomains. Store both the subdomain and registrable/root domain, and merge only when there is evidence they represent the same product.
- Preserve reporting period, geography, traffic type, and source.
- Keep unknown values as null/blank.
- Flag suspicious, malformed, parked, redirect-only, or inaccessible domains for manual review.

### 4.2 Website discovery score

Score each dimension from 0 to 5, then calculate:

`score = sum(dimension_score / 5 * dimension_weight)`

| Dimension | Weight | Guidance |
|---|---:|---|
| Small-scale fit | 20 | Is the site plausibly small relative to established category leaders? |
| Growth signal | 20 | Is referral growth positive and supported by enough data? |
| Checkout signal | 20 | Is there credible evidence the product links to Stripe Checkout? |
| Product focus | 20 | Is there a clear product and target user? |
| Data confidence | 20 | Are the traffic observations sufficiently complete and interpretable? |

Suggested labels:
- 80–100: A — investigate first.
- 65–79: B — investigate if capacity allows.
- 50–64: C — watchlist.
- Below 50: D — deprioritize.

A high score means “worth researching,” not “good business” or “validated demand.”

### 4.3 Exclusion / deprioritization signals

Usually deprioritize:
- Large, mature brands when the goal is early-stage opportunities.
- General retailers or unrelated high-volume commerce sites.
- Payment gateways, login portals, redirectors, and utility endpoints that are not standalone products.
- Domains with no identifiable product or target user.
- Inaccessible or parked domains.
- Records with too little data to interpret, unless there is independent evidence.

Do not exclude solely because a site is small, has low share, or has missing Similarweb rank. Mark uncertainty and seek corroborating evidence.

## 5. Stage 3 — Product and business-model research

For each shortlisted domain, investigate the official website and answer:

### Product
1. What does the product do?
2. What concrete task or problem does it address?
3. Who is the target user?
4. What is the user's workflow before and after using it?
5. What are the core features?
6. What makes it different from alternatives?
7. What technical, data, operational, or regulatory dependencies does it have?

### Monetization
Inspect the pricing and checkout flow where publicly accessible:
- Subscription, usage-based, per-task, one-time, or other model.
- Free tier and its limitations.
- Paid tiers and prices.
- Billing unit and usage limits.
- Individual, developer, SMB, or enterprise customer focus.
- How the product communicates value before asking for payment.

Only report prices visible in reliable sources. Record currency, billing period, date checked, and source URL. If unavailable, write “not verified.”

### Product maturity
Estimate maturity using multiple signals:
- Product launch date or public launch post.
- Domain history, where available.
- Product Hunt launch history.
- Historical social posts.
- Similarweb traffic history.
- Public company information.

Use labels such as:
- newly launched (verified evidence required);
- early traction (evidence required);
- growing;
- established;
- unknown.

Do not infer product age from Similarweb's `New` label.

## 6. Stage 4 — Discover real user problems

This is the most important stage. The goal is to understand what users struggle with, not merely list product features.

### 6.1 Search sources

Search:
1. Reddit — usage experiences, complaints, alternatives.
2. Hacker News — technical discussion and product feedback.
3. G2 — structured software reviews.
4. Product Hunt — launch comments and user feedback.
5. X — public user and developer discussion.
6. GitHub — Issues, Discussions, feature requests.
7. Google — product-specific reviews and comparisons.

Use sources that are relevant to the product's audience. Do not assume every platform is useful for every product.

### 6.2 Search query patterns

Use the product name, product category, and core task:

```text
"[product name]" problems
"[product name]" alternatives
"[product name]" complaints
"[product name]" too expensive
"[product name]" missing feature
"[product name]" feature request
"[product name]" not working
"[product name]" review
"[product category]" reddit
"[product category]" open source alternative
```

Search for both product-specific dissatisfaction and broader unmet needs in the category.

### 6.3 Evidence capture

For every user problem, record:

| Field | Description |
|---|---|
| `problem` | Clear description of the user's problem |
| `user_type` | Who experiences it |
| `original_quote` | Short verbatim excerpt, if useful and permitted |
| `source_url` | Direct source link |
| `published_at` | Post/review date |
| `context` | What the user was trying to accomplish |
| `frequency` | Number of independent observations |
| `severity` | Impact on the user's task |
| `current_workaround` | How the user solves it now |
| `payment_evidence` | Explicit evidence of willingness to pay, if any |
| `confidence` | High / Medium / Low, with rationale |

Preserve links to original evidence. Do not invent quotes, dates, frequency, or user intent.

### 6.4 Categorize problems

- Missing functionality.
- Poor usability or confusing workflow.
- High price or unsuitable pricing model.
- Slow performance.
- Reliability or accuracy problems.
- Missing integrations.
- Poor support or documentation.
- A specific user segment or workflow is unsupported.
- Manual work that could be automated.
- Data coverage or quality limitations.

Prioritize problems that block a real task, recur across independent users, and have an identifiable current workaround.

A single complaint is a lead, not proof of market demand.

## 7. Stage 5 — Competitor and opportunity analysis

For each promising problem, identify:
- Direct competitors.
- Indirect alternatives.
- Open-source options.
- Manual workflows and in-house workarounds.

Compare:

| Dimension | Existing option A | Existing option B | Potential opening |
|---|---|---|---|
| Core job | | | |
| Target user | | | |
| Price | | | |
| Ease of use | | | |
| Important limitations | | | |
| Integrations | | | |
| User complaints | | | |

Look for opportunities such as:
1. A large product serves many users, but a specific segment needs a simpler tool.
2. Existing products are too expensive for a narrow use case.
3. A particular workflow is poorly supported.
4. Users must combine multiple tools to finish one job.
5. Existing products are too complex for a simple task.
6. There is evidence of demand but few focused solutions.

Do not equate “few competitors” with “good opportunity.” Low competition can also mean low demand, poor economics, or high implementation barriers.

### Independent-developer fit

Prefer ideas that:
- Solve one well-defined job.
- Have a clear input and output.
- Can be built using existing APIs or AI capabilities.
- Do not require large proprietary datasets or heavy manual operations.
- Have manageable compliance and security requirements.
- Can be prototyped in roughly 1–7 days.
- Have plausible distribution channels such as SEO, communities, integrations, or useful content.

The 1–7 day estimate is a prioritization heuristic, not a promise.

## 8. Stage 6 — Opportunity score

Score the **problem/opportunity**, separately from the website-discovery score.

Score each dimension 0–5:

| Dimension | Weight | Evidence |
|---|---:|---|
| Pain severity | 25 | Does the problem materially block or degrade a task? |
| Frequency | 20 | Does it recur across independent users or workflows? |
| Willingness to pay | 25 | Is there explicit payment or spending evidence? |
| Competitive gap | 15 | Is there a meaningful, evidenced limitation in current options? |
| Build/distribution fit | 15 | Can an independent developer build and reach users economically? |

Formula:

`opportunity_score = sum(dimension_score / 5 * dimension_weight)`

Suggested interpretation:
- 80–100: prioritize validation.
- 65–79: validate if the evidence is credible.
- 50–64: monitor or gather more evidence.
- Below 50: do not invest development time yet.

Rules:
- Do not give a high willingness-to-pay score without evidence.
- Do not give a high demand score based only on AI-generated reasoning.
- Mark missing evidence explicitly.
- Include a short rationale and source links for every score.
- Scores are decision aids, not objective market measurements.

## 9. Stage 7 — Low-cost validation before building

Do not build a full product immediately.

### Validation sequence

1. Define one narrow target-user segment.
2. Find 10–20 plausible target users or relevant public communities.
3. Learn how they currently solve the problem.
4. Show a concrete proposed solution or clickable mockup.
5. Ask for a meaningful commitment: trial, pilot, data/sample submission, pre-order where appropriate, or payment.
6. Decide whether to continue, change the hypothesis, or stop.

### Experiment brief

Every experiment must state:
- Target user.
- Problem hypothesis.
- Proposed solution.
- Recruitment channel.
- Validation action.
- Timebox.
- Success threshold.
- Failure threshold.
- What result would change the decision.
- Next action.

Do not use page views or likes alone as proof of demand. Prefer actual task completion, repeated use, qualified pilot commitments, or payment.

## 10. Required output formats

### 10.1 Market scan report

```markdown
# Stripe Opportunity Discovery Report

## 1. Research scope
- Entry domain:
- Date range:
- Geography:
- Traffic type:
- Industry filters:
- Data source:
- Collection date:

## 2. Dataset overview
- Number of referring domains:
- Referral visits (if supplied):
- New labels:
- Trending labels:
- Missing-data limitations:

## 3. Candidate list
| Domain | Industry | Global Rank | Traffic Share | Change | New/Trending | Confidence |

## 4. Shortlist
For each candidate, explain why it merits further investigation.

## 5. Deprioritized domains
Explain the reason; do not imply the business is bad.

## 6. Data limitations
Explain estimates, missing fields, time period, and coverage limitations.
```

### 10.2 Individual product research report

```markdown
# Product Research: [Product]

## 1. Basic information
- Domain:
- Product name:
- Category:
- Official URL:
- Research date:

## 2. Product positioning
- Target users:
- Job/problem:
- Core workflow:
- Main features:
- Evidence:

