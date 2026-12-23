FROM mergeproof-python:3
USER root
RUN python -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: pytest==9.2.0
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
USER 65534:65534
