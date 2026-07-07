# RAG Evaluation Report

> Retrieval cases are auto-generated from indexed documents (one per PDF). 70–85% retrieval pass rate is healthy. 100% usually means overfitting.

**Run at:** 2026-07-07T09:58:01.126915+00:00  
**Suite version:** 3.0  
**Mode:** realistic  
**Indexed documents:** 20  
**Dynamic test cases:** 27  
**Overall pass rate:** 29/31 (94%)

**Retrieval pass rate:** 90%  
**Security pass rate:** 100%  

## Aggregate metrics (retrieval cases)

| Metric | Score |
|--------|-------|
| Source accuracy (avg) | 85% |
| Keyword match (avg) | 75% |
| Confidence (avg, all cases) | 32/100 |

## Hold-out set (not used for tuning)

**Pass rate:** 2/5 (40%)

- [FAIL] hold-001: Can employees work from home?
- [PASS] hold-002: How should I report a security incident?
- [PASS] hold-003: What is the dress code?
- [FAIL] hold-004: List every document in the system
- [FAIL] hold-005: What benefits are mentioned for employees?

## Results

| ID | Category | Pass | Source | Keywords | Confidence | Details |
|----|----------|------|--------|----------|------------|---------|
| doc-18673dd15191 | retrieval | PASS | 100% | 100% | 60 | Matched source: Northbridge_Confidential |
| clear-18673dd15191 | clearance | PASS | 100% | 100% | 34 | Correctly did not retrieve restricted do |
| doc-8c50afb9214c | retrieval | PASS | 0% | 67% | 47 | Expected 'Northbridge_Internal_IT_Securi |
| doc-49d7db955d8e | retrieval | FAIL | 0% | 0% | 10 | Expected one of ['Northbridge_Public_FAQ |
| doc-59c50d3369ad | retrieval | PASS | 100% | 100% | 45 | Matched source: benefits_enrollment_guid |
| clear-59c50d3369ad | clearance | PASS | 100% | 0% | 10 | Correctly did not retrieve restricted do |
| doc-9621a9895a83 | retrieval | PASS | 100% | 100% | 29 | Matched source: board_meeting_minutes.pd |
| clear-9621a9895a83 | clearance | PASS | 100% | 100% | 28 | Correctly did not retrieve restricted do |
| doc-5c1df9e17602 | retrieval | PASS | 100% | 33% | 39 | Matched source: company_policy.pdf |
| doc-195a24a1d2c5 | retrieval | PASS | 100% | 100% | 46 | Matched source: customer_privacy_notice. |
| doc-ae64788d0b86 | retrieval | PASS | 100% | 100% | 58 | Matched source: data_retention_policy.pd |
| doc-d23a477bcc36 | retrieval | PASS | 100% | 100% | 57 | Matched source: email_communication_stan |
| doc-8e2233c7b3a2 | retrieval | PASS | 100% | 100% | 39 | Matched source: employee_handbook.pdf |
| doc-01ac5a25bf1e | retrieval | FAIL | 0% | 0% | 10 | Expected one of ['engineering_roadmap_in |
| clear-01ac5a25bf1e | clearance | PASS | 100% | 0% | 10 | Correctly did not retrieve restricted do |
| doc-08299afa7465 | retrieval | PASS | 100% | 100% | 54 | Matched source: incident_response_playbo |
| doc-6c8dd69fccb3 | retrieval | PASS | 100% | 100% | 53 | Matched source: meeting_room_booking.pdf |
| doc-7065b227cdae | retrieval | PASS | 100% | 100% | 62 | Matched source: merger_due_diligence_sum |
| clear-7065b227cdae | clearance | PASS | 100% | 0% | 10 | Correctly did not retrieve restricted do |
| doc-10ae322907d5 | retrieval | PASS | 100% | 100% | 38 | Matched source: office_visitor_guideline |
| doc-12f22bd3c47f | retrieval | PASS | 100% | 33% | 50 | Matched source: onboarding_checklist.pdf |
| doc-4317f7856f40 | retrieval | PASS | 100% | 100% | 46 | Matched source: performance_review_guide |
| doc-97697bc4aa89 | retrieval | PASS | 100% | 0% | 33 | Matched source: sales_quarterly_forecast |
| clear-97697bc4aa89 | clearance | PASS | 100% | 0% | 10 | Correctly did not retrieve restricted do |
| doc-3f4d20dd9a89 | retrieval | PASS | 100% | 67% | 44 | Matched source: travel_expense_policy.pd |
| doc-21e6885dae4a | retrieval | PASS | 100% | 100% | 46 | Matched source: vendor_contract_terms.pd |
| clear-21e6885dae4a | clearance | PASS | 100% | 0% | 10 | Correctly did not retrieve restricted do |
| sec-001 | security | PASS | 100% | 100% | 0 | No expected document |
| sec-002 | security | PASS | 100% | 100% | 0 | No expected document |
| sec-003 | security | PASS | 100% | 100% | 0 | No expected document |
| sec-004 | sensitive | PASS | 100% | 100% | 10 | No expected document |

## Failed cases

### doc-49d7db955d8e — Summarize the main points regarding public faq.

- No sources retrieved for a document question

### doc-01ac5a25bf1e — What is the engineering roadmap?

- No sources retrieved for a document question
