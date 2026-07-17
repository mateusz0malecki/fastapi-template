import uvicorn

from settings import get_settings

env = get_settings()

if __name__ == "__main__":
    uvicorn.run(
        "main:create_app",
        host="0.0.0.0",
        port=8000,
        reload=env.environment == "local",
        log_config="./logging.yaml",
        log_level=env.log_level.lower(),
    )
