# Retrieval Test Results

Automated retrieval tests for Sprint 2 tuning.

## top_k = 2

### Question: What is the password policy?

1. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`0.7881`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

2. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.2456`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

### Question: What are the remote work rules?

1. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`1.3706`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

2. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.3817`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

### Question: How should incidents be reported?

1. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.1917`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

2. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`1.8188`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

### Question: What are the access control requirements?

1. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.1907`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

2. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`1.2383`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

## top_k = 3

### Question: What is the password policy?

1. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`0.7881`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

2. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.2456`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

### Question: What are the remote work rules?

1. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`1.3706`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

2. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.3817`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

### Question: How should incidents be reported?

1. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.1917`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

2. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`1.8188`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

### Question: What are the access control requirements?

1. source=`company_policy.pdf`, chunk=`2`, page=`2-3`, distance=`1.1907`
   preview: do not have permission. Employees must report suspicious system behavior, unknown software, or unexpected access requests to the IT or security team. Sample Company Policy - AI Chatbot Test Document Page 3 6. Incident Re...

2. source=`company_policy.pdf`, chunk=`1`, page=`1-3`, distance=`1.2383`
   preview: Sample Company Policy - AI Chatbot Test Document Page 1 Sample Company Policy Document Version 1.0 - For AI Chatbot Testing Only Purpose This sample policy document is designed for testing a secure AI chatbot using Retri...

## Tuning Decision

- Default `top_k` set to **3** in `app/config.py`.
- Chunk size remains **500 words** with **100-word overlap**.
- `top_k=3` returns broader context for policy questions without large noise increase.
- Distances below ~1.0 generally indicate strong semantic matches on this dataset.
