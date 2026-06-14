# Security Documentation

## Data Security

### At Rest
- **SQLite database**: Located at `data/warehouse/siop_warehouse.db`
- **Encryption**: Optional SQLCipher extension for encrypted DB via `DB_ENCRYPTION_KEY` env var
- **File permissions**: Container runs as non-root `app` user
- **CI secrets**: Managed via GitHub Secrets (not stored in repo)

### In Transit
- Pipeline runs locally or in Docker → no network data transfer
- Power BI Desktop → SQLite: local file access only
- Power BI Service → Power BI Desktop: encrypted connection (TLS)
- Slack alerts: HTTPS with webhook token

### Secrets Management
| Secret | Source | Used By |
|---|---|---|
| `SLACK_WEBHOOK` | `.env` / GitHub Secrets | slack alerting |
| `DB_ENCRYPTION_KEY` | `.env` / GitHub Secrets | database encryption |
| GitHub Token | GitHub Actions | CI/CD pipelines |

All `.env` files are `.gitignore`d.

## Row-Level Security (Power BI)

### Roles
1. **RegionAnalyst**: Can only see data for their assigned region
   ```dax
   DimCountry[Region] = USERNAME()
   ```
2. **CountryAnalyst**: Can only see data for their assigned country
   ```dax
   DimCountry[Country] = USERNAME()
   ```
3. **GlobalViewer**: Unrestricted access
   ```dax
   TRUE
   ```

### Implementation
- Roles defined in `powerbi/tabular-editor/rls_roles.json`
- Deployed via Tabular Editor script
- Applied at the dataset level in Power BI Service

## Code Security

### SAST (Static Analysis)
- **flake8**: Syntax and style checks
- **mypy**: Type checking
- **black**: Consistent formatting
- **pre-commit**: Automated checks before commits

### Dependencies
- All packages listed in `requirements.txt`
- Dependabot configured for weekly security updates
- Pinned dependency versions in `pyproject.toml`

## Secure Development Guidelines

1. **Never commit secrets** — All secrets go in `.env` or GitHub Secrets
2. **Validate all inputs** — Raw data validated before processing
3. **Log sanitization** — No secrets in logs
4. **Principle of least privilege** — Application runs as non-root user
5. **Immutable infrastructure** — Docker containers are immutable
6. **Dependency scanning** — Dependabot alerts for vulnerable packages

## Incident Response

### Data Breach
1. Rotate all secrets (`.env`, GitHub Secrets)
2. Revoke Slack webhook
3. Delete any exposed database copies
4. Investigate access logs
5. Regenerate DB encryption key

### Pipeline Compromise
1. Stop scheduled tasks
2. Roll back to last known good commit
3. Run full security audit
4. Review all modified files
5. Resume after clean bill of health
