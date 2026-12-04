from __future__ import annotations

import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from celery.schedules import crontab
from django.core.exceptions import ImproperlyConfigured
from django.utils.csp import CSP

from config.settings.env import env_bool, env_int, env_json, env_list, env_str

PROJECT_ROOT = Path(__file__).resolve().parents[3]

INSECURE_FALLBACK_SECRET_KEY = "insecure-local-only-key-change-before-production"
SECRET_KEY = env_str("DJANGO_SECRET_KEY", INSECURE_FALLBACK_SECRET_KEY)
if SECRET_KEY == INSECURE_FALLBACK_SECRET_KEY and env_str("DJANGO_SETTINGS_MODULE") not in {
    "config.settings.local",
    "config.settings.test",
    "config.settings.test_postgresql",
}:
    # Only the local and test modules may boot on a key everyone in the repository knows.
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be set for any settings module other than local or test."
    )
DEBUG = False
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", ("localhost", "127.0.0.1"))
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
CSRF_FAILURE_VIEW = "apps.common.views.csrf_failure"

# Cloudflare Quick Tunnels generate a different hostname for each session. Keep the
# suffix rule in settings (rather than only in .env) so a pre-existing process
# environment cannot accidentally omit it.
cloudflare_quick_tunnel_host = ".trycloudflare.com"
if cloudflare_quick_tunnel_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(cloudflare_quick_tunnel_host)
cloudflare_quick_tunnel_origin = "https://*.trycloudflare.com"
if cloudflare_quick_tunnel_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(cloudflare_quick_tunnel_origin)

INTELLIGENCE_ATTACHMENT_RETRY_LIMIT = env_int("INTELLIGENCE_ATTACHMENT_RETRY_LIMIT", 6)
CICA_REPORTING_URL = env_str("CICA_REPORTING_URL")
CICA_REPORTING_SHARED_SECRET = env_str("CICA_REPORTING_SHARED_SECRET")
# Accepted only by the internal Node renderer during a controlled secret rotation.
# Django always sends the active secret above.
CICA_REPORTING_PREVIOUS_SHARED_SECRET = env_str("CICA_REPORTING_PREVIOUS_SHARED_SECRET")
CICA_REPORTING_TIMEOUT_SECONDS = env_int("CICA_REPORTING_TIMEOUT_SECONDS", 30)
ASAAS_WEBHOOK_TOKEN = env_str("ASAAS_WEBHOOK_TOKEN")
# E3: cobrança automática por Asaas. Desligada por padrão; sem chave nada é chamado. A chave é
# segredo do ambiente (Fly secrets), nunca banco nem log. Sandbox até a homologação.
ASAAS_API_KEY = env_str("ASAAS_API_KEY", "")
ASAAS_ENVIRONMENT = env_str("ASAAS_ENVIRONMENT", "sandbox")
BILLING_COLLECTION_ENABLED = env_bool("BILLING_COLLECTION_ENABLED", False)
TOKEN_BILLING_ENABLED = env_bool("TOKEN_BILLING_ENABLED", False)
RECONCILIATION_DOMINIO_EXPORT_HOMOLOGATED = env_bool(
    "RECONCILIATION_DOMINIO_EXPORT_HOMOLOGATED", False
)
RECONCILIATION_DOMINIO_PREVIEW_ORGANIZATION_IDS = env_list(
    "RECONCILIATION_DOMINIO_PREVIEW_ORGANIZATION_IDS"
)
# D-393: offices (UUIDs) that use the data directly, without human review steps.
CICA_DIRECT_USE_ORGANIZATION_IDS = env_list("CICA_DIRECT_USE_ORGANIZATION_IDS")
# D-445 item 3: data de corte da fase C por empresa ("<uuid da empresa>=AAAA-MM", separados por
# vírgula). Vazia por padrão: sem data, o fechamento nunca lança na empresa real.
CICA_MONTH_CLOSE_CUTOVER = env_list("CICA_MONTH_CLOSE_CUTOVER")
RECONCILIATION_TESSERACT_PATH = os.environ.get("RECONCILIATION_TESSERACT_PATH", "")
RECONCILIATION_TESSDATA_PATH = os.environ.get("RECONCILIATION_TESSDATA_PATH", "")
DEMO_ENTRY_ENABLED = env_bool("DEMO_ENTRY_ENABLED", False)
DEMO_ORGANIZATION_SLUG = env_str("DEMO_ORGANIZATION_SLUG", "escritorio-demo")
# The public switch must not bypass incomplete per-visitor progress isolation.
DEMO_SESSION_ISOLATION_READY = env_bool("DEMO_SESSION_ISOLATION_READY", False)

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]
THIRD_PARTY_APPS = [
    "axes",
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
    "oauth2_provider",
]
LOCAL_APPS = [
    "apps.common",
    "apps.accounts",
    "apps.organizations",
    "apps.audit",
    "apps.privacy",
    "apps.fiscal_calendar",
    "apps.hub",
    "apps.platform",
    "apps.intelligence",
    "apps.integra",
    "apps.knowledge",
    "apps.triage",
    "apps.profitability",
    "apps.crosscheck",
    "apps.closing",
    "apps.delivery",
    "apps.rpa",
    "apps.folha",
    "apps.fgts",
    "apps.det",
    "apps.fap",
    "apps.admissions",
    "apps.mcpgateway",
]
INSTALLED_APPS = [*DJANGO_APPS, *THIRD_PARTY_APPS, *LOCAL_APPS]

# Onde vivem os contratos de consulta do módulo Rentabilidade. O padrão é
# `contracts/datasets/` na raiz do repositório; a variável existe para a imagem
# de container, que copia os contratos para outro caminho.
DATASET_CATALOG_ROOT = env_str("DATASET_CATALOG_ROOT", "")
# A sincronização do ERP para o módulo Rentabilidade. Desligada por padrão, como
# toda integração antes de homologada: com ela em falso o agente recebe uma lista
# de contratos vazia e nenhuma execução é aberta.
PROFITABILITY_SYNC_ENABLED = env_bool("PROFITABILITY_SYNC_ENABLED", False)
# A consulta de UF ao Domínio pelo agente Windows (dataset `fiscal_counterparts`, ainda
# `validated: false`). Desligada por padrão (D-300): com ela em falso a tela só oferece o
# arquivo CSV/XLSX e as rotas do agente respondem 404.
CONTRAPROVA_AGENT_ENABLED = env_bool("CONTRAPROVA_AGENT_ENABLED", False)
# Fila RPA do agente Windows (folha, FGTS, DET, FAP, admissões). Desligada por padrão: com ela
# em falso as rotas `/api/agent/v2/rpa/` respondem 404 e nenhum trabalho é entregue.
RPA_AGENT_ENABLED = env_bool("RPA_AGENT_ENABLED", False)
# Chave global do clique de emitir guia no FGTS Digital. Desligada por padrão; além dela o
# escritório precisa ter fonte validada e emissão liberada (`apps.fgts.models.FgtsSettings`).
FGTS_EMISSAO_HABILITADA = env_bool("FGTS_EMISSAO_HABILITADA", False)
# Credencial (conta de serviço) da planilha de controle da folha; vazio = marcações adiadas.
PLANILHA_FOLHA_CREDENTIALS_FILE = env_str("PLANILHA_FOLHA_CREDENTIALS_FILE", "")

# Expediente (apps.common.offhours): fora dele, sem ninguém usando, o agente Windows leva 503
# antes de qualquer consulta e a recuperação do beat roda uma vez por hora, para o Neon suspender.
OFFHOURS_GATE_ENABLED = env_bool("OFFHOURS_GATE_ENABLED", False)
OFFHOURS_TIMEZONE = env_str("OFFHOURS_TIMEZONE", "America/Sao_Paulo")
OFFHOURS_START_HOUR = env_int("OFFHOURS_START_HOUR", 7)
OFFHOURS_END_HOUR = env_int("OFFHOURS_END_HOUR", 20)
OFFHOURS_HUMAN_GRACE_MINUTES = env_int("OFFHOURS_HUMAN_GRACE_MINUTES", 30)

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "apps.common.middleware.OffHoursAgentGateMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "apps.common.middleware.RequestContextMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.middleware.MfaEnforcementMiddleware",
    "apps.organizations.middleware.OrganizationContextMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "axes.middleware.AxesMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [PROJECT_ROOT / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.csp",
            ],
        },
    },
]

database_url = env_str("DATABASE_URL")
db_engine = env_str("DB_ENGINE", "postgresql" if database_url else "sqlite")
if database_url:
    parsed_database_url = urlparse(database_url)
    if parsed_database_url.scheme not in {"postgres", "postgresql"}:
        raise RuntimeError("DATABASE_URL must use the postgres or postgresql scheme.")
    query_options = {key: values[-1] for key, values in parse_qs(parsed_database_url.query).items()}
    if env_bool("DB_SSL_REQUIRE", False):
        query_options.setdefault("sslmode", "require")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": unquote(parsed_database_url.path.lstrip("/")),
            "USER": unquote(parsed_database_url.username or ""),
            "PASSWORD": unquote(parsed_database_url.password or ""),
            "HOST": parsed_database_url.hostname or "",
            "PORT": parsed_database_url.port or 5432,
            "CONN_MAX_AGE": env_int("DB_CONN_MAX_AGE", 60),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": query_options,
        }
    }
elif db_engine == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": PROJECT_ROOT / "db.sqlite3",
        }
    }
elif db_engine == "postgresql":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env_str("DB_NAME", "saas"),
            "USER": env_str("DB_USER", "saas"),
            "PASSWORD": env_str("DB_PASSWORD"),
            "HOST": env_str("DB_HOST", "127.0.0.1"),
            "PORT": env_str("DB_PORT", "5432"),
            "CONN_MAX_AGE": env_int("DB_CONN_MAX_AGE", 60),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": {
                **({"sslmode": "require"} if env_bool("DB_SSL_REQUIRE", False) else {}),
            },
        }
    }
else:
    raise RuntimeError("DB_ENGINE must be either 'sqlite' or 'postgresql'.")

# The shared intelligence corpus is physically isolated from per-office data.
# A deployment may share a PostgreSQL server, but it must use another database;
# production requires the explicit URL so an accidental same-database setup fails.
knowledge_database_url = env_str("KNOWLEDGE_DATABASE_URL")
if knowledge_database_url:
    parsed_knowledge_url = urlparse(knowledge_database_url)
    if parsed_knowledge_url.scheme not in {"postgres", "postgresql"}:
        raise RuntimeError("KNOWLEDGE_DATABASE_URL must use the postgres or postgresql scheme.")
    knowledge_options = {
        key: values[-1] for key, values in parse_qs(parsed_knowledge_url.query).items()
    }
    if env_bool("KNOWLEDGE_DB_SSL_REQUIRE", env_bool("DB_SSL_REQUIRE", False)):
        knowledge_options.setdefault("sslmode", "require")
    DATABASES["knowledge"] = {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parsed_knowledge_url.path.lstrip("/")),
        "USER": unquote(parsed_knowledge_url.username or ""),
        "PASSWORD": unquote(parsed_knowledge_url.password or ""),
        "HOST": parsed_knowledge_url.hostname or "",
        "PORT": parsed_knowledge_url.port or 5432,
        "CONN_MAX_AGE": env_int("DB_CONN_MAX_AGE", 60),
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": knowledge_options,
    }
elif db_engine == "sqlite":
    DATABASES["knowledge"] = {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": PROJECT_ROOT / "knowledge.sqlite3",
    }
else:
    DATABASES["knowledge"] = {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env_str("KNOWLEDGE_DB_NAME", "hubcontador_knowledge"),
        "USER": env_str("KNOWLEDGE_DB_USER", env_str("DB_USER", "saas")),
        "PASSWORD": env_str("KNOWLEDGE_DB_PASSWORD", env_str("DB_PASSWORD")),
        "HOST": env_str("KNOWLEDGE_DB_HOST", env_str("DB_HOST", "127.0.0.1")),
        "PORT": env_str("KNOWLEDGE_DB_PORT", env_str("DB_PORT", "5432")),
        "CONN_MAX_AGE": env_int("DB_CONN_MAX_AGE", 60),
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {"sslmode": "require"}
        if env_bool("KNOWLEDGE_DB_SSL_REQUIRE", env_bool("DB_SSL_REQUIRE", False))
        else {},
    }
DATABASE_ROUTERS = ["apps.knowledge.routers.SharedKnowledgeRouter"]

redis_url = env_str("REDIS_URL")
FLY_APP_NAME = env_str("FLY_APP_NAME")
deployment_name = env_str("APP_NAME") or FLY_APP_NAME or "saas"

# Host-agnostic client-IP resolution (see apps.common.network.client_ip). Set whichever
# matches the deployment; both default to trusting only the direct peer.
TRUSTED_PROXY_IPS = env_list("TRUSTED_PROXY_IPS")
TRUSTED_PROXY_COUNT = env_int("TRUSTED_PROXY_COUNT", 0)
if redis_url:
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": redis_url,
            "OPTIONS": {
                "CLIENT_CLASS": "django_redis.client.DefaultClient",
                "SOCKET_CONNECT_TIMEOUT": 3,
                "SOCKET_TIMEOUT": 3,
                "IGNORE_EXCEPTIONS": False,
            },
            "KEY_PREFIX": env_str("CACHE_KEY_PREFIX", deployment_name),
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "saas-local-cache",
        }
    }

AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "apps.accounts.backends.IdentifierBackend",
    "django.contrib.auth.backends.ModelBackend",
]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True
# Accounting screens show values in the thousands; pt-BR needs the dot separator.
USE_THOUSAND_SEPARATOR = True

STATIC_URL = "/static/"
STATIC_ROOT = PROJECT_ROOT / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = PROJECT_ROOT / "media"
LOGIN_URL = "hub:login"
LOGIN_REDIRECT_URL = "hub:dashboard"
LOGOUT_REDIRECT_URL = "hub:home"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    # Arquivos do Contraprova (SPED, XML, relatório). Alias próprio para que, em produção,
    # a leitura do objeto S3 vá para disco acima de alguns MiB em vez de ocupar a memória
    # inteira do worker (django-storages lê o objeto todo em RAM por padrão).
    "crosscheck": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
# Fail safe: the admin and the interactive API docs are off unless a settings module or
# the environment opts in. local.py turns them on for development; production keeps them
# off. A deployment that forgets to use production.py therefore does not expose them.
ADMIN_ENABLED = env_bool("ADMIN_ENABLED", False)
API_DOCS_ENABLED = env_bool("API_DOCS_ENABLED", False)
# Local development may grant the platform developer a full test session. Production
# pins this off: support sessions can inspect metadata but cannot mutate tenant data.
PLATFORM_DEVELOPER_FULL_ACCESS = env_bool("PLATFORM_DEVELOPER_FULL_ACCESS", False)

# The readiness probe stays unauthenticated and unthrottled so that a cache outage can
# never turn a "degraded" answer into a 500. Memoising the result per worker keeps the
# endpoint from being a cheap way to hammer the database instead.
HEALTH_READINESS_CACHE_SECONDS = env_int("HEALTH_READINESS_CACHE_SECONDS", 5)

SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"
SESSION_COOKIE_AGE = env_int("SESSION_COOKIE_AGE_SECONDS", 43_200)
SESSION_COOKIE_HTTPONLY = True
SESSION_SAVE_EVERY_REQUEST = False
CSRF_COOKIE_HTTPONLY = True
# Secure by default; local.py relaxes this for plain-HTTP development and production.py
# pins it True. A new settings module thus cannot silently ship insecure cookies.
SESSION_COOKIE_SECURE = env_bool("SESSION_COOKIE_SECURE", True)
CSRF_COOKIE_SECURE = env_bool("CSRF_COOKIE_SECURE", True)
# "Lax" assumes the browser client is same-site. A SPA served from a different site
# needs "None" (which production enforces alongside Secure) or the session cookie is
# never sent with the cross-site XHR.
SESSION_COOKIE_SAMESITE = env_str("SESSION_COOKIE_SAMESITE", "Lax")
CSRF_COOKIE_SAMESITE = env_str("CSRF_COOKIE_SAMESITE", "Lax")

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "base-uri": [CSP.SELF],
    "connect-src": [CSP.SELF],
    "font-src": [CSP.SELF],
    "form-action": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
    "img-src": [CSP.SELF, "data:", "https:"],
    "object-src": [CSP.NONE],
    "script-src": [CSP.SELF],
    "style-src": [CSP.SELF, CSP.UNSAFE_INLINE],
}

# Cloudflare Turnstile no cadastro de escritório novo (E2). Chave vazia = desligado e o cadastro
# fica como era; a página só abre a CSP para a Cloudflare quando as duas chaves existem.
TURNSTILE_SITE_KEY = env_str("TURNSTILE_SITE_KEY", "")
TURNSTILE_SECRET_KEY = env_str("TURNSTILE_SECRET_KEY", "")
TURNSTILE_CHECK_HOSTNAME = env_bool("TURNSTILE_CHECK_HOSTNAME", True)

CORS_ALLOWED_ORIGINS = env_list("DJANGO_CORS_ALLOWED_ORIGINS")
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [
    "accept",
    "authorization",
    "content-type",
    "x-csrftoken",
    "x-organization-id",
    "x-request-id",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.common.exceptions.api_exception_handler",
    "DEFAULT_PAGINATION_CLASS": "apps.common.pagination.DefaultPagination",
    "PAGE_SIZE": 50,
    # Throttle buckets are keyed by the validated edge IP, never by a forwarded header.
    "DEFAULT_THROTTLE_CLASSES": [
        "apps.common.throttling.IPAnonRateThrottle",
        "apps.common.throttling.IPUserRateThrottle",
    ],
    # Defence in depth: anything that still uses DRF's own get_ident must not read
    # X-Forwarded-For, which is fully caller-controlled.
    "NUM_PROXIES": 0,
    "DEFAULT_THROTTLE_RATES": {
        "anon": env_str("API_THROTTLE_ANON", "30/minute"),
        "user": env_str("API_THROTTLE_USER", "300/minute"),
        "privacy": env_str("API_THROTTLE_PRIVACY", "10/hour"),
        "organization_create": env_str("API_THROTTLE_ORGANIZATION_CREATE", "10/day"),
        "login": env_str("API_THROTTLE_LOGIN", "10/minute"),
    },
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
}

# Plain Django views that reach a database, an ODBC link or a paid API are outside DRF's
# throttles, so they carry their own budget.
MCP_RATE_LIMIT_PER_MINUTE = env_int("MCP_RATE_LIMIT_PER_MINUTE", 60)

# Gateway MCP externo (Fase 2 do MCP do Domínio, D-333): Claude e ChatGPT entram com o login
# do CICA por OAuth 2.1. Desligado por padrão: com a chave em falso todas as rotas respondem
# 404 e nada muda para o resto do sistema. A URL pública é a origem (https://host, sem barra
# no fim); sem ela o gateway não liga, porque `resource` e `iss` precisam ser fixos.
MCP_GATEWAY_ENABLED = env_bool("MCP_GATEWAY_ENABLED", False)
MCP_GATEWAY_PUBLIC_URL = env_str("MCP_GATEWAY_PUBLIC_URL", "").rstrip("/")
MCP_GATEWAY_ALLOWED_ORIGINS = env_list("MCP_GATEWAY_ALLOWED_ORIGINS")
MCP_GATEWAY_RATE_LIMIT_PER_MINUTE = env_int("MCP_GATEWAY_RATE_LIMIT_PER_MINUTE", 60)
MCP_GATEWAY_ORG_RATE_LIMIT_PER_MINUTE = env_int("MCP_GATEWAY_ORG_RATE_LIMIT_PER_MINUTE", 240)
MCP_GATEWAY_REGISTRATION_PER_HOUR = env_int("MCP_GATEWAY_REGISTRATION_PER_HOUR", 30)
# Redirecionamentos aceitos no cadastro do cliente (comparação exata, RFC 9700 §2.1). Os
# loopbacks sem porta cobrem o Claude Code e o MCP Inspector (RFC 8252 §7.3).
MCP_GATEWAY_REDIRECT_URIS = [
    "https://claude.ai/api/mcp/auth_callback",
    "https://claude.com/api/mcp/auth_callback",
    "https://chatgpt.com/connector_platform_oauth_redirect",
    *env_list("MCP_GATEWAY_EXTRA_REDIRECT_URIS"),
]
# Modelos do DOT: nomes fixos (sem troca de modelo); as migracoes de `mcpgateway` leem estes.
OAUTH2_PROVIDER_APPLICATION_MODEL = "oauth2_provider.Application"
OAUTH2_PROVIDER_ACCESS_TOKEN_MODEL = "oauth2_provider.AccessToken"
OAUTH2_PROVIDER_ID_TOKEN_MODEL = "oauth2_provider.IDToken"
OAUTH2_PROVIDER_GRANT_MODEL = "oauth2_provider.Grant"
OAUTH2_PROVIDER_REFRESH_TOKEN_MODEL = "oauth2_provider.RefreshToken"
OAUTH2_PROVIDER_DEVICE_GRANT_MODEL = "oauth2_provider.DeviceGrant"
MCP_GATEWAY_CIMD_HOSTS = env_list("MCP_GATEWAY_EXTRA_CIMD_HOSTS")
MCP_GATEWAY_SCOPE = "mcp:read"
OAUTH2_PROVIDER = {
    "SCOPES": {MCP_GATEWAY_SCOPE: "Consultar dados do escritório"},
    "DEFAULT_SCOPES": [MCP_GATEWAY_SCOPE],
    "PKCE_REQUIRED": True,
    "COMPLIANT_BCP_RFC9700_PKCE_METHOD": True,
    "COMPLIANT_BCP_RFC9700_TOKEN_STORAGE": True,
    "COMPLIANT_BCP_RFC9700_AUTHZ_RESPONSE_ISS": True,
    "COMPLIANT_BCP_RFC9700_ACCESS_TOKEN_TRANSPORT": True,
    "COMPLIANT_BCP_RFC9700_PASSWORD_GRANT": True,
    "COMPLIANT_BCP_RFC9700_IMPLICIT_GRANT": True,
    "COMPLIANT_BCP_RFC9700_REFRESH_TOKEN": True,
    "AUTHORIZATION_CODE_EXPIRE_SECONDS": 60,
    "ACCESS_TOKEN_EXPIRE_SECONDS": 3600,
    "REFRESH_TOKEN_EXPIRE_SECONDS": 60 * 60 * 24 * 30,
    "ROTATE_REFRESH_TOKEN": True,
    "REFRESH_TOKEN_REUSE_PROTECTION": True,
    "REFRESH_TOKEN_GRACE_PERIOD_SECONDS": 0,
    "REQUEST_APPROVAL_PROMPT": "force",
    "ALLOWED_REDIRECT_URI_SCHEMES": ["https", "http"],
    "ALLOW_LOCALHOST_LOOPBACK": True,
    "OAUTH2_RESPONSE_TYPES_SUPPORTED": ["code"],
    "OAUTH2_GRANT_TYPES_SUPPORTED": ["authorization_code", "refresh_token"],
    "OAUTH2_TOKEN_ENDPOINT_AUTH_METHODS_SUPPORTED": ["none"],
    "DCR_ENABLED": True,
    "DCR_REGISTRATION_TOKEN_EXPIRE_SECONDS": 3600,
    "DCR_REGISTRATION_PERMISSION_CLASSES": ("apps.mcpgateway.registration.RegistrationPermission",),
    "CIMD_ENABLED": True,
    "CIMD_METADATA_FETCHER": "apps.mcpgateway.registration.RedirectCheckedFetcher",
    "OAUTH2_VALIDATOR_CLASS": "apps.mcpgateway.validators.McpValidator",
    "CIMD_REGISTRATION_PERMISSION_CLASSES": ("oauth2_provider.cimd.HostAllowlistCIMDPermission",),
    "CIMD_ALLOWED_HOSTS": ["claude.ai", "claude.com", "chatgpt.com", *MCP_GATEWAY_CIMD_HOSTS],
    "RESOURCE_SERVER_TOKEN_RESOURCE_VALIDATOR": "apps.mcpgateway.conf.resource_matches",
    "OIDC_ISS_ENDPOINT": f"{MCP_GATEWAY_PUBLIC_URL}/oauth" if MCP_GATEWAY_PUBLIC_URL else "",
    "OAUTH2_PROTECTED_RESOURCE_IDENTIFIER": (
        f"{MCP_GATEWAY_PUBLIC_URL}/mcp" if MCP_GATEWAY_PUBLIC_URL else ""
    ),
    "OAUTH2_PROTECTED_RESOURCE_AUTHORIZATION_SERVERS": (
        [f"{MCP_GATEWAY_PUBLIC_URL}/oauth"] if MCP_GATEWAY_PUBLIC_URL else []
    ),
    "OAUTH2_PROTECTED_RESOURCE_NAME": "CICA",
}
LEAD_RATE_LIMIT_PER_HOUR = env_int("LEAD_RATE_LIMIT_PER_HOUR", 5)
MFA_ATTEMPTS_PER_MINUTE = env_int("MFA_ATTEMPTS_PER_MINUTE", 8)

# Integra Contador (Serpro). Authentication needs the office's own e-CNPJ A1 certificate
# presented as the TLS client identity, so the file lives outside the repository and only
# its path is configured. "trial" is the demonstration gateway and costs nothing.
INTEGRA_ENVIRONMENT = env_str("INTEGRA_ENVIRONMENT", "trial")
INTEGRA_CONSUMER_KEY = env_str("INTEGRA_CONSUMER_KEY")
INTEGRA_CONSUMER_SECRET = env_str("INTEGRA_CONSUMER_SECRET")
INTEGRA_CERTIFICATE_PATH = env_str("INTEGRA_CERTIFICATE_PATH")
INTEGRA_CERTIFICATE_PASSWORD = env_str("INTEGRA_CERTIFICATE_PASSWORD")
INTEGRA_CONTRATANTE_CNPJ = env_str("INTEGRA_CONTRATANTE_CNPJ")
INTEGRA_AUTOR_PEDIDO_CNPJ = env_str("INTEGRA_AUTOR_PEDIDO_CNPJ")
CICA_CLAUDE_API_KEY = env_str("CICA_CLAUDE_API_KEY")
# D-395: DE-PARA second opinion, only for listed offices in direct use, with a global spend cap.
CICA_DEPARA_AI_ORGANIZATION_IDS = env_list("CICA_DEPARA_AI_ORGANIZATION_IDS")
CICA_DEPARA_AI_MODEL = env_str("CICA_DEPARA_AI_MODEL", "claude-haiku-5-5")
CICA_DEPARA_AI_DAILY_CENTS = env_int("CICA_DEPARA_AI_DAILY_CENTS", 100)
CICA_DEPARA_AI_MONTHLY_CENTS = env_int("CICA_DEPARA_AI_MONTHLY_CENTS", 500)

# The product owns provider apps; each office only consents to its own mailbox.
# Keep both providers off until Mewstack has registered and homologated the apps.
TRIAGE_OAUTH_BASE_URL = env_str("TRIAGE_OAUTH_BASE_URL")
TRIAGE_MS_OAUTH_ENABLED = env_bool("TRIAGE_MS_OAUTH_ENABLED", False)
TRIAGE_MS_CLIENT_ID = env_str("TRIAGE_MS_CLIENT_ID")
TRIAGE_MS_CLIENT_SECRET = env_str("TRIAGE_MS_CLIENT_SECRET")
TRIAGE_GOOGLE_OAUTH_ENABLED = env_bool("TRIAGE_GOOGLE_OAUTH_ENABLED", False)
TRIAGE_GOOGLE_CLIENT_ID = env_str("TRIAGE_GOOGLE_CLIENT_ID")
TRIAGE_GOOGLE_CLIENT_SECRET = env_str("TRIAGE_GOOGLE_CLIENT_SECRET")
TRIAGE_GOOGLE_PERSONAL_VERIFIED = env_bool("TRIAGE_GOOGLE_PERSONAL_VERIFIED", False)
# Candidate local antimalware transport. Disabled until the office-facing policy and
# deployment are approved; TCP is hard-wired to loopback by the adapter.
TRIAGE_CLAMD_SOCKET = env_str("TRIAGE_CLAMD_SOCKET")
TRIAGE_CLAMD_PORT = env_int("TRIAGE_CLAMD_PORT", 0)
TRIAGE_EMAIL_POLL_ENABLED = env_bool("TRIAGE_EMAIL_POLL_ENABLED", False)
# OCR of scanned PDFs and images runs on its own Celery queue (triage_ocr) and costs worker
# time: off by default; each office also needs TriagePolicy.ocr_enabled and a monthly budget.
TRIAGE_OCR_ENABLED = env_bool("TRIAGE_OCR_ENABLED", False)
TRIAGE_TESSERACT_CMD = env_str("TRIAGE_TESSERACT_CMD")
TRIAGE_OCR_TIMEOUT = max(10, env_int("TRIAGE_OCR_TIMEOUT", 120))
TRIAGE_OCR_MAX_PAGES = max(1, env_int("TRIAGE_OCR_MAX_PAGES", 10))
TRIAGE_EMAIL_POLL_INTERVAL_MINUTES = max(1, env_int("TRIAGE_EMAIL_POLL_INTERVAL_MINUTES", 5))

# Contributor distribution in the official NFS-e ADN. Disabled until the first
# production-restricted certificate pilot is explicitly homologated.
NFSE_ADN_SYNC_ENABLED = env_bool("NFSE_ADN_SYNC_ENABLED", False)
NFSE_ADN_ENVIRONMENT = env_str("NFSE_ADN_ENVIRONMENT", "trial")
NFSE_ADN_POLL_INTERVAL_MINUTES = max(5, env_int("NFSE_ADN_POLL_INTERVAL_MINUTES", 15))

# D-304/D-305: collection by procuração for offices created after D-304. Off by default;
# with it off the beat schedule and every legacy task stay exactly as they were. The lane
# only runs against the production ADN (procurações are not registered in the restricted
# environment) and never touches an office that collects with each company's A1.
NFSE_PROCURACAO_SYNC_ENABLED = env_bool("NFSE_PROCURACAO_SYNC_ENABLED", False)
NFSE_PROCURACAO_POLL_INTERVAL_MINUTES = max(1, env_int("NFSE_PROCURACAO_POLL_INTERVAL_MINUTES", 2))

# E14: radar Simples/MEI (tela e aba). Só lê NFS-e já coletada; desligado, a aba não aparece e a
# rota devolve 404, então nenhum escritório atual vê diferença.
SIMPLES_RADAR_ENABLED = env_bool("SIMPLES_RADAR_ENABLED", False)

SPECTACULAR_SETTINGS = {
    "TITLE": "SaaS Backend API",
    "DESCRIPTION": "Versioned API for the reusable SaaS backend.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = env_str("DEFAULT_FROM_EMAIL", "no-reply@localhost")
SERVER_EMAIL = env_str("SERVER_EMAIL", DEFAULT_FROM_EMAIL)

DATA_UPLOAD_MAX_MEMORY_SIZE = env_int("DATA_UPLOAD_MAX_MEMORY_SIZE", 10 * 1024 * 1024)
FILE_UPLOAD_MAX_MEMORY_SIZE = env_int("FILE_UPLOAD_MAX_MEMORY_SIZE", 2_621_440)
# Cap the shape of a request, not just its size: bound the number of POST fields and
# uploaded files so a single request cannot exhaust CPU/memory building huge structures.
DATA_UPLOAD_MAX_NUMBER_FIELDS = env_int("DATA_UPLOAD_MAX_NUMBER_FIELDS", 1_000)
DATA_UPLOAD_MAX_NUMBER_FILES = env_int("DATA_UPLOAD_MAX_NUMBER_FILES", 100)
FILE_UPLOAD_PERMISSIONS = 0o640

FIELD_ENCRYPTION_ACTIVE_KEY_ID = env_str("FIELD_ENCRYPTION_ACTIVE_KEY_ID")
FIELD_ENCRYPTION_KEYS = env_json("FIELD_ENCRYPTION_KEYS", {})
PRIVACY_HMAC_KEY = env_str("PRIVACY_HMAC_KEY")
MEWPULSE_INGEST_URL = env_str("MEWPULSE_INGEST_URL")
MEWPULSE_INGEST_TOKEN = env_str("MEWPULSE_INGEST_TOKEN")
MEWGUARD_POSTURE_URL = env_str("MEWGUARD_POSTURE_URL")
PRIVACY_REQUEST_TARGET_DAYS = env_int("PRIVACY_REQUEST_TARGET_DAYS", 15)
# The reverse proxy must verify the certificate and overwrite the two forwarded
# headers; Django then binds that verified client certificate to one EdgeAgent.
EDGE_AGENT_MTLS_REQUIRED = env_bool("EDGE_AGENT_MTLS_REQUIRED", False)
EDGE_AGENT_MTLS_PROXY_SECRET = env_str("EDGE_AGENT_MTLS_PROXY_SECRET")
EDGE_AGENT_CA_CERT_PATH = env_str("EDGE_AGENT_CA_CERT_PATH")
EDGE_AGENT_CA_KEY_PATH = env_str("EDGE_AGENT_CA_KEY_PATH")
EDGE_AGENT_INSTALLER_URL = env_str("EDGE_AGENT_INSTALLER_URL")
EDGE_AGENT_LATEST_VERSION = env_str("EDGE_AGENT_LATEST_VERSION", "")

AXES_ENABLED = True
AXES_CLIENT_IP_CALLABLE = "apps.common.network.client_ip"
AXES_FAILURE_LIMIT = env_int("AXES_FAILURE_LIMIT", 5)
AXES_COOLOFF_TIME = timedelta(minutes=env_int("AXES_COOLOFF_MINUTES", 30))
AXES_USE_ATTEMPT_EXPIRATION = True
AXES_RESET_ON_SUCCESS = True
# (username, ip_address) alone never stops a distributed brute force against one account:
# an attacker rotating source addresses is never locked out, and the login throttle is
# keyed per IP too, so it rotates away as well. The username-only group closes that. It
# does let a third party lock somebody out on purpose, which for fiscal data is the lesser
# harm - and the cooloff releases it. A deployment that weighs availability higher opts out.
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
if env_bool("AXES_LOCKOUT_BY_USERNAME", True):
    AXES_LOCKOUT_PARAMETERS.append(["username"])
AXES_HANDLER = "axes.handlers.cache.AxesCacheHandler"
AXES_CACHE = "default"
AXES_USERNAME_FORM_FIELD = "email"
AXES_USERNAME_CALLABLE = "apps.accounts.security.axes_username"
AXES_SENSITIVE_PARAMETERS = ["password"]
AXES_HTTP_RESPONSE_CODE = 429
AXES_ENABLE_RETRY_AFTER_HEADER = True
AXES_LOCKOUT_CALLABLE = "apps.accounts.security.axes_lockout_response"
CELERY_BROKER_URL = env_str("CELERY_BROKER_URL", redis_url or "memory://")
CELERY_RESULT_BACKEND = env_str("CELERY_RESULT_BACKEND", redis_url or "cache+memory://")
CELERY_TASK_DEFAULT_QUEUE = env_str("CELERY_QUEUE_NAME", f"{deployment_name}-default")
# Task modules that autodiscovery (`<app>.tasks`) does not reach.
CELERY_IMPORTS = ("apps.hub.tasks_procuracao", "apps.hub.tasks_radar")
CELERY_TASK_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_TASK_SOFT_TIME_LIMIT = env_int("CELERY_TASK_SOFT_TIME_LIMIT_SECONDS", 270)
CELERY_TASK_TIME_LIMIT = env_int("CELERY_TASK_TIME_LIMIT_SECONDS", 300)
CELERY_WORKER_MAX_TASKS_PER_CHILD = env_int("CELERY_WORKER_MAX_TASKS_PER_CHILD", 500)
BACKGROUND_RECOVERY_INTERVAL_MINUTES = max(
    10, env_int("BACKGROUND_RECOVERY_INTERVAL_MINUTES", 15)
)


def aligned_periodic_minutes(minutes: int) -> crontab | timedelta:
    """Coalesce periodic database work into shared wake-up windows when possible."""

    if minutes <= 60 and 60 % minutes == 0:
        return crontab(minute=f"*/{minutes}")
    return timedelta(minutes=minutes)


CELERY_BEAT_SCHEDULE = {
    "purge-expired-month-close-sources": {  # D-445 item 4, dentro do expediente
        "task": "hub.purge_expired_month_close_sources",
        "schedule": crontab(hour=10, minute=20),
    },
    "dominio-statement-cycle": {  # D-448: a cada 2 h no expediente do agente
        "task": "hub.dominio_statement_cycle",
        "schedule": crontab(minute=10, hour="8-18/2", day_of_week="mon-sat"),
    },
    "dominio-statement-discovery": {  # D-453: depois do ciclo, no mesmo expediente
        "task": "hub.dominio_statement_discovery",
        "schedule": crontab(minute=40, hour="8-18/2", day_of_week="mon-sat"),
    },
    "generate-recurring-activities": {
        "task": "hub.generate_recurring_activities",
        "schedule": timedelta(hours=1),
    },
    "refresh-demo-operations": {
        "task": "hub.refresh_demo_operations",
        "schedule": crontab(hour=0, minute=20),
    },
    "notify-due-activities": {
        "task": "hub.notify_due_activities",
        "schedule": crontab(hour=7, minute=30),
    },
    "notify-expiring-certificates": {
        "task": "hub.notify_expiring_certificates",
        "schedule": crontab(hour=7, minute=35),
    },
    "purge-read-notifications": {
        "task": "hub.purge_read_notifications",
        "schedule": crontab(hour=3, minute=10),
    },
    # Fecha execuções que o agente abriu e abandonou. A própria tarefa não faz
    # nada com `PROFITABILITY_SYNC_ENABLED` em falso.
    "reap-stale-profitability-runs": {
        "task": "profitability.reap_stale_runs",
        "schedule": crontab(hour=4, minute=10),
    },
    "advance-tenant-lifecycles": {
        "task": "platform.advance_tenant_lifecycles",
        "schedule": crontab(hour=0, minute=1),
    },
    "close-previous-billing-competence": {
        "task": "platform.close_previous_competence",
        "schedule": crontab(hour=0, minute=5),
    },
    "refresh-approved-knowledge-chunks": {
        "task": "intelligence.refresh_knowledge_chunks",
        "schedule": crontab(hour=2, minute=10),
    },
    "refresh-shared-knowledge-chunks": {
        "task": "intelligence.refresh_shared_knowledge_chunks",
        "schedule": crontab(hour=2, minute=25),
    },
    "purge-expired-intelligence-conversations": {
        "task": "intelligence.purge_expired_conversations",
        "schedule": crontab(hour=2, minute=40),
    },
    "retry-pending-intelligence-attachments": {
        "task": "intelligence.retry_pending_attachments",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "dispatch-active-nfse-syncs": {
        "task": "hub.dispatch_active_nfse_syncs",
        "schedule": aligned_periodic_minutes(NFSE_ADN_POLL_INTERVAL_MINUTES),
    },
    "refresh-nfse-facts": {
        "task": "hub.refresh_nfse_facts",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "refresh-reform-radar": {
        "task": "hub.refresh_reform_sources",
        "schedule": crontab(hour=5, minute=20),
    },
    "recover-reconciliation-runs": {
        "task": "hub.recover_reconciliation_runs",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "dispatch-waiting-reconciliation-runs": {
        "task": "hub.dispatch_waiting_reconciliation_runs",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "recover-financial-report-exports": {
        "task": "hub.recover_financial_report_exports",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "recover-triage-pipeline": {
        "task": "triage.recover_pipeline",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "dispatch-waiting-financial-report-exports": {
        "task": "hub.dispatch_waiting_financial_report_exports",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    # Contraprova: retoma conferências cuja tarefa morreu e apaga arquivos de entrada
    # vencidos (24 h) e resultados com mais de 90 dias (D-302).
    "recover-crosscheck-runs": {
        "task": "crosscheck.recover_runs",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "dispatch-client-deliveries": {
        "task": "delivery.dispatch_due",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    # Fila RPA do agente Windows e blocos por escritório (todos desligados por padrão).
    "rpa-release-expired": {
        "task": "rpa.release_expired",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    },
    "folha-schedule-daily": {
        "task": "folha.schedule_daily",
        "schedule": crontab(hour=6, minute=0),
    },
    "folha-flush-sheet-marks": {
        "task": "folha.flush_sheet_marks",
        "schedule": aligned_periodic_minutes(5),
    },
    "admissions-expire": {
        "task": "admissions.expire",
        "schedule": crontab(hour=3, minute=50),
    },
    "purge-expired-crosscheck": {
        "task": "crosscheck.purge_expired",
        "schedule": crontab(hour=3, minute=40),
    },
}

if CICA_CLAUDE_API_KEY:
    CELERY_BEAT_SCHEDULE["reconcile-stale-claude-attempts"] = {
        "task": "intelligence.reconcile_claude_attempts",
        "schedule": aligned_periodic_minutes(BACKGROUND_RECOVERY_INTERVAL_MINUTES),
    }

if TRIAGE_EMAIL_POLL_ENABLED:
    CELERY_BEAT_SCHEDULE["dispatch-active-triage-mailboxes"] = {
        "task": "triage.dispatch_active_mailboxes",
        "schedule": aligned_periodic_minutes(TRIAGE_EMAIL_POLL_INTERVAL_MINUTES),
    }

# E5: alarms of the procuração collection. Cheap and harmless for an office on A1 per company.
CELERY_BEAT_SCHEDULE["notify-office-certificates"] = {
    "task": "hub.notify_office_certificates",
    "schedule": crontab(hour=7, minute=40),
}
CELERY_BEAT_SCHEDULE["notify-lost-procuracoes"] = {
    "task": "hub.notify_lost_procuracoes",
    "schedule": crontab(hour=7, minute=45),
}

# E4: retention of roster uploads. Cheap and harmless for an office that never imported one.
CELERY_BEAT_SCHEDULE["purge-roster-artifacts"] = {
    "task": "hub.purge_roster_artifacts",
    "schedule": crontab(hour=3, minute=50),
}

if BILLING_COLLECTION_ENABLED:
    CELERY_BEAT_SCHEDULE["platform-enforce-payment-policy"] = {
        "task": "platform.enforce_payment_policy",
        "schedule": crontab(hour=0, minute=10),
    }
    CELERY_BEAT_SCHEDULE["platform-reconcile-payments"] = {
        "task": "platform.reconcile_payments",
        "schedule": aligned_periodic_minutes(10),
    }

if SIMPLES_RADAR_ENABLED:
    CELERY_BEAT_SCHEDULE["notify-simples-radar"] = {
        "task": "hub.notify_simples_radar",
        "schedule": crontab(hour=7, minute=40),
    }

if NFSE_PROCURACAO_SYNC_ENABLED:
    CELERY_BEAT_SCHEDULE["dispatch-procuracao-syncs"] = {
        "task": "hub.dispatch_procuracao_syncs",
        "schedule": aligned_periodic_minutes(NFSE_PROCURACAO_POLL_INTERVAL_MINUTES),
    }
    CELERY_BEAT_SCHEDULE["check-procuracao-lane"] = {
        "task": "hub.check_procuracao_lane",
        "schedule": crontab(minute=17),
    }

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "request_context": {"()": "apps.common.logging.RequestContextFilter"},
        "redact": {"()": "apps.common.logging.RedactSecretsFilter"},
    },
    "formatters": {
        "json": {"()": "apps.common.logging.JsonFormatter"},
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "filters": ["request_context", "redact"],
            "formatter": "json",
        }
    },
    "root": {"handlers": ["console"], "level": env_str("LOG_LEVEL", "INFO")},
    "loggers": {
        "django.db.backends": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
        "django.security": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}
