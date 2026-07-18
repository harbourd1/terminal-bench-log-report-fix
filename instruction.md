Analyze the Apache-style access log at `/app/access.log` and save a JSON traffic
summary to `/app/report.json`.

Success criteria:

1. `/app/report.json` exists and contains one valid JSON object with exactly
   three fields: integer `total_requests`, integer `unique_ips`, and string
   `top_path`.
2. `total_requests` equals the number of non-empty records containing a client
   IP and a quoted `METHOD PATH HTTP/version` request line, counting every HTTP
   method.
3. `unique_ips` equals the number of distinct client IP addresses among the
   valid records counted for criterion 2.
4. `top_path` equals the most frequently requested path taken from the quoted
   request lines counted for criterion 2, including its query string when
   present. If multiple paths tie for the highest count, use the
   lexicographically smallest path.
