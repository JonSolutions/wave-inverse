FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e

RUN apt-get update \
    && apt-get install -y --no-install-recommends util-linux \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 candidate \
    && find / -xdev -type f -perm /6000 -exec chmod a-s {} +

ENV PIP_DEFAULT_TIMEOUT=600 \
    PIP_RETRIES=20 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN pip install --no-cache-dir \
    numpy==2.5.3 \
    scipy==1.18.1 \
    pytest==8.4.1 \
    pytest-json-ctrf==0.3.5

RUN mkdir -p /app
WORKDIR /app
COPY . /tests/
RUN chmod -R go-rwx /tests
