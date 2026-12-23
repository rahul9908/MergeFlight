FROM python@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc
RUN apk upgrade --no-cache
USER 65534:65534
