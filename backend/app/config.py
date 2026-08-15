from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    DATABASE_URL: str
    REDIS_URL: str = "redis://redis:6379/0"
    BLOCKCHAIN_RPC_URL: str = "http://blockchain:8545"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    IPFS_API_KEY: str = ""
    IPFS_API_SECRET: str = ""
    CONTRACT_ADDRESS: str = ""
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    DEPLOYMENT_FILE_PATH: str = "/app/deployments/localhost.json"
    IPFS_GATEWAY_URL: str = "https://gateway.pinata.cloud/ipfs/"
    IPFS_STORAGE_DIR: str = "/tmp/ipfs_mock"
    BLOCKCHAIN_CHAIN_ID: int = 31337
    BLOCKCHAIN_GAS_LIMIT: int = 3000000
    BLOCKCHAIN_TX_TIMEOUT: int = 120
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
