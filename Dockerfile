# syntax=docker/dockerfile:1.29@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183
# Keep this syntax directive! It's used to enable Docker BuildKit

FROM ghcr.io/prefix-dev/pixi@sha256:6cfb5a02a0574a627495fd4b31e639342f8888d4fd54430072e09307c10f8a50 AS build

SHELL ["sh", "-exc"]
WORKDIR /app

# Copy only lock + manifest first (cache key layer)
COPY pyproject.toml pixi.lock README.md ./
COPY src/aoc src/aoc

# Synchronize DEPENDENCIES without the application itself.
# This layer is cached until pixi.lock or pyproject.toml change.
# You can create `/app` using `uv venv` in a separate `RUN`
# step to have it cached, but with pixi it's so fast, it's not worth
# it and we let `pixi install` create it for us automagically.
RUN --mount=type=cache,target=/root/.cache \
    pixi install --frozen

# Copy Application code
COPY . .

##########################################################################

FROM debian:13.8-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0

SHELL ["sh", "-exc"]
WORKDIR /app

# renovate: debian suite=trixie depName=python3
ARG PYTHON3_VERSION="3.13.5-1"
# renovate: debian suite=trixie depName=libpython3.13
ARG LIBPYTHON3_VERSION="3.13.5-2+deb13u5"
# renovate: debian suite=trixie depName=python-is-python3
ARG PYTHON_IS_PYTHON3_VERSION="3.13.3-1"
# renovate: debian suite=trixie depName=ca-certificates
ARG CA_CERTIFICATES_VERSION="20250419+deb13u1"
# renovate: debian suite=trixie depName=libxml2
ARG LIBXML2_VERSION="2.12.7+dfsg+really2.9.14-2.1+deb13u3"
# renovate: debian suite=trixie depName=libstdc++6
ARG LIBSTDCXX6_VERSION="14.2.0-19"
# renovate: debian suite=trixie depName=libgl1
ARG LIBGL1_VERSION="1.7.0-1+b2"
# renovate: debian suite=trixie depName=libx11-6
ARG LIBX11_6_VERSION="2:1.8.12-1"
# renovate: debian suite=trixie depName=libxext6
ARG LIBXEXT6_VERSION="2:1.3.4-1+b3"
# renovate: debian suite=trixie depName=libxrender1
ARG LIBXRENDER1_VERSION="1:0.9.12-1"


# Note how the runtime dependencies differ from build-time ones.
# Notably, there is no uv either!
RUN <<EOT
export DEBIAN_FRONTEND=noninteractive
apt-get update -qy
apt-get install -qyy \
    -o APT::Install-Recommends=false \
    -o APT::Install-Suggests=false \
    ca-certificates="${CA_CERTIFICATES_VERSION}" \
    libstdc++6="${LIBSTDCXX6_VERSION}" \
    libgl1="${LIBGL1_VERSION}" \
    libx11-6="${LIBX11_6_VERSION}" \
    libxext6="${LIBXEXT6_VERSION}" \
    libxrender1="${LIBXRENDER1_VERSION}"
apt-get clean
rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

groupadd --system app
useradd --system --home-dir /app --gid app app
EOT


# Optional: add the application virtualenv to search path.
ENV PATH="/app/.pixi/envs/default/bin:$PATH"

# Copy the pre-built `/app` directory to the runtime container
# and change the ownership to user app and group app in one step.
COPY --from=build --chown=app:app /app /app

USER app

# Strictly optional, but I like it for introspection of what I've built
# and run a smoke test that the application can, in fact, be imported.
RUN <<EOT
python -V
python -Im site
python -Ic 'import aoc'
EOT

ENTRYPOINT ["/app/.pixi/envs/default/bin/aoc"]
# See <https://hynek.me/articles/docker-signals/>.
STOPSIGNAL SIGINT
