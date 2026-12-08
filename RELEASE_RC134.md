# 1.0 RC134
- A failed SDK script download can be retried explicitly without page reload; successful SDK loads are shared as before. A partially loaded SDK still requires reload.
- Explore retries after connectivity returns when the provider previously failed. Manual standard-map selection and WebGL interruption remain respected.
- Search requests pause for 60 seconds after HTTP 429 and 30 seconds after HTTP 503, with standard search fallback. No new persistent search data or automatic repeat of failed queries.
- Active driving failures still require explicit re-enable when safely stopped. Hosted setup remains opt-in, with shared quota protection retained. No live requests or deployment.
