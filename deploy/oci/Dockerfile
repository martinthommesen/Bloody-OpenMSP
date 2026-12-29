# Use only the seven files from stage_native and the pinned Ubuntu time-zone
# package in the build context. BuildKit mounts them for this step alone.
FROM docker.io/library/ubuntu@sha256:59ece4bf6b7ecc5850550e13c2703fd252715fa4b0108bddb402651f68274c4c

ARG MANIFEST_SHA256
RUN --network=none --mount=type=bind,target=/inputs \
    set -eu && cd /inputs && \
    test "${#MANIFEST_SHA256}" -eq 64 && \
    printf '%s  SHA256SUMS\n' "$MANIFEST_SHA256" | sha256sum --check --strict - && \
    sha256sum --check --strict SHA256SUMS && \
    echo '4310a039863c3dbc4924c4c9521abe7810f8b73b41c166ff421fa09b4c123afa  tzdata_2026f-0ubuntu0.26.04.1_all.deb' | sha256sum --check --strict - && \
    DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC dpkg --install tzdata_2026f-0ubuntu0.26.04.1_all.deb && \
    install -d -m 0755 /opt/openmsp && \
    install -m 0555 openmsp /opt/openmsp/ && \
    install -m 0444 LICENSE package.blood package.lock INSTALL.md RELEASE.json SHA256SUMS /opt/openmsp/

WORKDIR /opt/openmsp
USER 10001:10001
RUN --network=none ["/opt/openmsp/openmsp", "verify-runtime"]
ENTRYPOINT ["/opt/openmsp/openmsp"]
CMD ["verify-runtime"]
