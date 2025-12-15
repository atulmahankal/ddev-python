
ARG BASE_IMAGE
FROM $BASE_IMAGE

RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="/usr/local/bin" sh
COPY fastapi.conf /etc/supervisor/conf.d/fastapi.conf
