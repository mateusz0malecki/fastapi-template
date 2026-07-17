ARG         PLATFORM=linux/amd64
ARG         PYTHON_VER=3.14

# ==========
# BUILD STAGE
# ==========
FROM        --platform=${PLATFORM} python:${PYTHON_VER} AS build

# Download the latest uv installer, install it and then remove it
ADD         https://astral.sh/uv/install.sh /install.sh
RUN         chmod -R 755 /install.sh && /install.sh && rm /install.sh

# Set up the UV environment path correctly
ENV         PATH="/root/.local/bin:${PATH}"

WORKDIR     /code

COPY        ./backend/pyproject.toml ./backend/uv.lock ./

ARG         DEV=false
RUN         if [ $DEV = "true" ]; \
                then uv sync ; \
            else uv sync --no-dev ; \
            fi

# ==========
# RUN STAGE
# ==========
FROM        --platform=${PLATFORM} python:${PYTHON_VER} AS run

WORKDIR     /code/src

COPY        --from=build /code/.venv /code/.venv
ENV         PATH="/code/.venv/bin:$PATH"

COPY        ./backend/src/ /code/src

EXPOSE      8000

CMD         ["bash", "-c", "python run.py"]
