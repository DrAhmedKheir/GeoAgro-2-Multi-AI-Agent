from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8080

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"
    use_llm: bool = False

    weather_provider: str = "open_meteo"
    weather_api_key: str | None = None

    gee_enabled: bool = False
    gee_service_account: str | None = None
    gee_private_key_path: str | None = None
    gee_project_id: str | None = None

    iot_mode: str = "csv"
    iot_mqtt_broker: str | None = None
    iot_mqtt_port: int = 1883
    iot_mqtt_topic: str = "geoagro/+/sensors"
    iot_api_url: str | None = None
    iot_api_key: str | None = None

    apsim_mode: str = "fallback"  # fallback, cli, server
    apsim_exe_path: str | None = None
    apsim_workdir: str = "data/apsim_runs"
    apsim_server_url: str | None = None

    rag_db_dir: str = "data/rag_db"
    manuals_dir: str = "data/manuals"

    expert_review_confidence_threshold: float = 0.70
    api_token: str = "change-me"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
