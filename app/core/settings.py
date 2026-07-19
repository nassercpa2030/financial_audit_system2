from pathlib import Path
import os

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


def get_env_file_path():
    """Choose env file from FDS_ENV_FILE if set, otherwise config/{APP_ENV}.env, fallback to config/development.env"""
    env_file = os.getenv('FDS_ENV_FILE')
    if env_file and Path(env_file).exists():
        return Path(env_file)

    app_env = os.getenv('APP_ENV', 'development')
    config_env_file = BASE_DIR / "config" / f"{app_env}.env"
    if config_env_file.exists():
        return config_env_file

    return BASE_DIR / "config" / "development.env"


def get_database_url(
    app_env: str | None = None,
    database_url: str | None = None,
    pg_host: str | None = None,
    pg_port: str | None = None,
    pg_db: str | None = None,
    pg_user: str | None = None,
    pg_password: str | None = None,
) -> str:
    """Build database URL from resolved configuration values with production safety."""
    app_env = app_env or os.getenv('APP_ENV', 'development')

    if database_url is None:
        database_url = os.getenv('DATABASE_URL')
    if database_url:
        return database_url

    if pg_host is None:
        pg_host = os.getenv('POSTGRES_HOST')
    if pg_port is None:
        pg_port = os.getenv('POSTGRES_PORT')
    if pg_db is None:
        pg_db = os.getenv('POSTGRES_DB')
    if pg_user is None:
        pg_user = os.getenv('POSTGRES_USER')
    if pg_password is None:
        pg_password = os.getenv('POSTGRES_PASSWORD')

    if app_env == 'testing':
        pg_host = pg_host or 'localhost'
        pg_port = pg_port or '5432'
        pg_db = pg_db or 'fds_test'
        pg_user = pg_user or 'fds_user'

        if not pg_password:
            raise ValueError("POSTGRES_PASSWORD must be set in environment variables for testing")

        return f"postgresql://{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_db}"

    if app_env == 'production':
        missing_vars = [
            var
            for var, val in [
                ('POSTGRES_HOST', pg_host),
                ('POSTGRES_DB', pg_db),
                ('POSTGRES_USER', pg_user),
                ('POSTGRES_PASSWORD', pg_password),
            ]
            if not val
        ]

        if missing_vars:
            raise ValueError(f"Production environment requires: {', '.join(missing_vars)}")

        port = pg_port or '5432'
        return f"postgresql://{pg_user}:{pg_password}@{pg_host}:{port}/{pg_db}"

    pg_host = pg_host or 'localhost'
    pg_port = pg_port or '5432'
    pg_db = pg_db or 'fds_dev'
    pg_user = pg_user or 'fds_user'

    if not pg_password:
        raise ValueError("POSTGRES_PASSWORD must be set in environment variables")

    return f"postgresql://{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_db}"


class Settings(BaseSettings):
    APP_NAME: str = "Financial Draft System"
    APP_VERSION: str = "V.4.0.0"
    APP_PHASE_TITLE: str = "PostgreSQL Full Cutover"
    APP_PHASE_SUMMARY: str = "Complete PostgreSQL migration and remove legacy database traces."
    APP_NEXT_STEP: str = "Complete production settings and migrations."
    APP_ENV: str = "development"
    PROJECT_ROOT: str = str(BASE_DIR)
    UPLOADS_DIR: str = str(BASE_DIR / 'uploads')
    SESSION_SECRET_KEY: str = ""  # Must be set in environment

    # PostgreSQL configuration
    DATABASE_URL: str = ""
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "fds_dev"
    POSTGRES_USER: str = "fds_user"
    POSTGRES_PASSWORD: str = ""  # Must be set in environment

    model_config = SettingsConfigDict(
        env_file=get_env_file_path(),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.DATABASE_URL = get_database_url(
            app_env=self.APP_ENV,
            database_url=self.DATABASE_URL,
            pg_host=self.POSTGRES_HOST,
            pg_port=self.POSTGRES_PORT,
            pg_db=self.POSTGRES_DB,
            pg_user=self.POSTGRES_USER,
            pg_password=self.POSTGRES_PASSWORD,
        )

        # Allow testing environment with fallback values
        if self.APP_ENV == 'testing':
            if not self.SESSION_SECRET_KEY:
                self.SESSION_SECRET_KEY = "test-secret-key-for-testing-only-32-chars-minimum"
        elif self.APP_ENV == 'production' and not self.SESSION_SECRET_KEY:
            raise ValueError(
                "SESSION_SECRET_KEY must be set in environment variables for production. "
                "Please set a secure, random session secret key (minimum 32 characters)."
            )
        elif not self.SESSION_SECRET_KEY:
            raise ValueError(
                "SESSION_SECRET_KEY must be set in environment variables. "
                "Please set a secure, random session secret key (minimum 32 characters)."
            )


settings = Settings()
