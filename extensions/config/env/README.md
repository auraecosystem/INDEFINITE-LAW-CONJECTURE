# .env — environment configuration

**Status:** configuration guidance; not a secret-storage system.

## Purpose
Provide local non-secret defaults and references to externally managed secrets.

## Example (.env.example only)
```dotenv
AURA_ENV=development
AURA_LOG_LEVEL=INFO
AURA_API_TOKEN_REF=secret://aura/dev/api-token
```

## Safety
Commit only sanitized `.env.example` files. Add real `.env` files to `.gitignore`. Never commit API keys, passwords, OAuth tokens, private keys, or production secrets.
