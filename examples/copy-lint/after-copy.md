# Automated HTTP Security Header Auditing

Gateway checks verify 14 response headers across staging routes before every deployment. The scanner runs in CI and posts SARIF findings straight to pull requests without manual triage.

Tripled Q3 traffic pushed p95 proxy latency past 2.0 s, cutting checkout completion by 18%. Moving header checks out-of-band drops inline overhead to 0.4 ms per request (95% CI 0.3-0.5 ms, n = 5,000) with 97.1% precision (+3.7 pts over regex, n = 1,200). [Download CI Benchmark Report (PDF, 1.4 MB)](reports/ci-benchmark.pdf)
