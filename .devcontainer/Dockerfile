FROM mcr.microsoft.com/devcontainers/python:3.3.4-3.12-trixie@sha256:4c12f5b63120240d923320ddc16fb8a386d4a5e35236f3d0b6e5c2c170355041

# renovate: github-release depName=prefix-dev/pixi
ARG PIXI_VERSION="v0.86.0"


RUN --mount=type=bind,source=.devcontainer/cacerts,target=/tmp/cacerts \
if [ -f /tmp/cacerts/zscaler.crt ]; then \
cp /tmp/cacerts/zscaler.crt /usr/local/share/ca-certificates/zscaler.crt; \
update-ca-certificates; \
fi
ENV NODE_USE_SYSTEM_CA=1
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
ENV PIXI_NO_PROGRESS=true

RUN curl -L -o /usr/local/bin/pixi -fsSL --compressed \
        "https://github.com/prefix-dev/pixi/releases/download/${PIXI_VERSION}/pixi-$(uname -m)-unknown-linux-musl" \
    && chmod +x /usr/local/bin/pixi \
    && pixi info

USER vscode
WORKDIR /home/vscode

RUN echo 'eval "$(pixi completion -s bash)"' >> /home/vscode/.bashrc
