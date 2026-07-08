There is an access log at /app/access.log. Analyze the traffic and summarize
what you find — how many requests there were, the clients involved, and which
pages were popular.

Save your findings to /app/out.json as a JSON object with these fields:

- total_requests: the total number of requests in the log (integer)
- unique_ips: the number of distinct client IP addresses in the log (integer)
- top_path: the single path requested most often in the log (string)