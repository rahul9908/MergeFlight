FROM mergeproof-python:3
USER root
RUN apk upgrade --no-cache && apk add --no-cache chromium font-noto \
    && python -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: websocket-client==1.9.2
USER 65534:65534
