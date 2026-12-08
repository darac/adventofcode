FROM mcr.microsoft.com/devcontainers/python:3.3.2-3.12-trixie@sha256:79a80515d78783e761af1db255e92767c4e887a2d56dbeb85e7753da8c12dc16

# renovate: github-release depName=prefix-dev/pixi
ARG PIXI_VERSION="v0.85.0"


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
