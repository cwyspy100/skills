## 11. Evidence and quality rules

Every material claim must be labeled:
- **Verified** — supported by a reliable source.
- **Inference** — a reasoned interpretation of verified evidence.
- **Unknown / To verify** — evidence is missing or ambiguous.

Never:
1. Treat Checkout visits as successful payments.
2. Treat referral share as revenue share.
3. Treat referral growth as revenue growth.
4. Treat `New` as product launch date.
5. Invent traffic, revenue, pricing, customer counts, quotes, or dates.
6. Treat one complaint as validated demand.
7. Treat a lack of competitors as proof of opportunity.
8. Recommend building before defining a validation test.
9. Pad candidate counts with weak leads.

Use direct source links and dates wherever available. Distinguish Similarweb estimates from first-party facts.

## 12. V1 implementation boundary

### Must support
1. Read user-provided Similarweb CSV/XLSX exports.
2. Parse and normalize available columns.
3. Deduplicate domains while preserving subdomains.
4. Filter by industry, rank, change, and discovery labels.
5. Generate a candidate list with traceable source data.
6. Research public product pages and pricing.
7. Collect public user feedback and complaints.
8. Identify competitors and potential gaps.
9. Score website candidates and problem opportunities separately.
10. Generate Markdown reports.

### Out of scope for V1
- Automatically creating or purchasing Similarweb accounts.
- Bypassing authentication, access restrictions, or anti-bot controls.
- Purchasing data.
- Automatically building, deploying, or advertising products.
- Claiming access to private payment or merchant transaction data.

### Future versions
- V1.1: multiple industries and payment-entry domains; historical comparisons.
- V1.2: persistent candidate database; change tracking; newly observed domain alerts.
- V2.0: structured Reddit/HN/G2/Product Hunt feedback collection; AI extraction, deduplication, clustering, competitor mapping, and opportunity tracking.

## 13. Success criteria

The Skill is successful when it helps the user:
1. Find relevant small or emerging products from a large referral dataset.
2. Understand the product and its target users.
3. Find real, traceable user problems.
4. Identify a meaningful gap in existing alternatives.
5. Form a specific and falsifiable product hypothesis.
6. Validate demand cheaply before building.
7. Eventually obtain real user feedback and, ideally, the first payment.

**North star:** repeatably turn a payment-referral signal into a validated user problem and a low-cost product experiment.
