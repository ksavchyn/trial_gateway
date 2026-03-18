-- =============================================================
-- AI Gateway Traffic Analysis Queries
-- =============================================================
-- Replace <catalog>, <schema>, and <inference_table_name> with your actual values.
-- The inference table name is shown on the AI Gateway endpoint page → right sidebar → Inference Table link.
-- Replace <gateway-endpoint-name> with your AI Gateway endpoint name.
-- =============================================================


-- ----- INFERENCE TABLE QUERIES -----
-- These query the full request/response payloads logged by AI Gateway.
-- Data typically appears within a few minutes of sending requests.


-- 1. View recent requests with parsed prompts and responses
SELECT
    request_id,
    event_time,
    status_code,
    latency_ms,
    request:messages[1]:content AS user_prompt,
    response:choices[0]:message:content AS answer,
    response:usage:total_tokens AS total_tokens,
    requester
FROM <catalog>.<schema>.<inference_table_name>
ORDER BY event_time DESC
LIMIT 20;


-- 2. Aggregate traffic by response category (shows what the agent classified)
SELECT
    response:choices[0]:message:content AS category,
    COUNT(*) AS ticket_count,
    AVG(response:usage:total_tokens::INT) AS avg_tokens,
    AVG(latency_ms) AS avg_latency_ms
FROM <catalog>.<schema>.<inference_table_name>
WHERE status_code = 200
GROUP BY category
ORDER BY ticket_count DESC;


-- 3. Show successful vs failed requests
SELECT
    status_code,
    COUNT(*) AS request_count
FROM <catalog>.<schema>.<inference_table_name>
GROUP BY status_code
ORDER BY status_code;


-- ----- USAGE TRACKING SYSTEM TABLE QUERIES -----
-- These query the system-wide usage tracking table.
-- NOTE: There may be a lag of up to ~1 hour before data appears.
-- The account admin must have enabled the ai-gateway system table schema.


-- 4. View recent usage tracking data
SELECT
    endpoint_name,
    event_time,
    requester,
    status_code,
    input_tokens,
    output_tokens,
    total_tokens,
    latency_ms,
    destination_name,
    destination_model
FROM system.ai_gateway.usage
WHERE endpoint_name = '<gateway-endpoint-name>'
ORDER BY event_time DESC
LIMIT 20;


-- 5. Show rate limiting in action — successful vs blocked requests
SELECT
    status_code,
    COUNT(*) AS request_count
FROM system.ai_gateway.usage
WHERE endpoint_name = '<gateway-endpoint-name>'
GROUP BY status_code;


-- 6. Usage summary — total tokens and cost visibility per requester
SELECT
    requester,
    COUNT(*) AS total_requests,
    SUM(input_tokens) AS total_input_tokens,
    SUM(output_tokens) AS total_output_tokens,
    SUM(total_tokens) AS total_tokens,
    AVG(latency_ms) AS avg_latency_ms
FROM system.ai_gateway.usage
WHERE endpoint_name = '<gateway-endpoint-name>'
    AND status_code = 200
GROUP BY requester
ORDER BY total_tokens DESC;
