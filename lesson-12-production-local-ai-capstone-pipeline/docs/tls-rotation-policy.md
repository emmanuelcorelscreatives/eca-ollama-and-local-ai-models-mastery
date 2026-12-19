# Policy: Nginx Reverse Proxy TLS Rotation

## Renewal Window
- All internal and public TLS certificates on the Nginx reverse proxy must rotate when fewer than 14 days remain.
- Always run sudo nginx -t to validate syntax and certificate chain readability before reloading.

## Post-Rotation Verification
1. Reload gracefully with sudo systemctl reload nginx so active API streams are not dropped.
2. Confirm HTTPS 443 serves the new leaf certificate and HTTP Basic Auth rejects unauthenticated requests with 401.
