# BuildKit mounts the staged release and the pinned Ubuntu packages only
# during installation. Pass dpkg exactly the files whose hashes we checked.
FROM docker.io/library/ubuntu@sha256:59ece4bf6b7ecc5850550e13c2703fd252715fa4b0108bddb402651f68274c4c

ARG MANIFEST_SHA256
RUN --network=none --mount=type=bind,target=/inputs \
    set -eu && cd /inputs && \
    test "${#MANIFEST_SHA256}" -eq 64 && \
    printf '%s  SHA256SUMS\n' "$MANIFEST_SHA256" | sha256sum --check --strict - && \
    sha256sum --check --strict SHA256SUMS && \
    echo '5c8fb35ef5ce95292deba4698080f8cc848ec29f4fd691b5852b0afabdd0f022  ubuntu-amd64.sha256' | sha256sum --check --strict - && \
    sha256sum --check --strict ubuntu-amd64.sha256 && \
    set -- && \
    while read -r digest package; do set -- "$@" "$package"; done < ubuntu-amd64.sha256 && \
    DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC dpkg --install "$@" && \
    install -d -m 0755 /opt/openmsp && \
    test -s BLOOD-WEB-NOTICE.txt && \
    install -m 0555 openmsp /opt/openmsp/ && \
    install -m 0444 LICENSE BLOOD-WEB-NOTICE.txt package.blood package.lock INSTALL.md RELEASE.json SHA256SUMS /opt/openmsp/ && \
    cd /opt/openmsp && \
    printf '%s  SHA256SUMS\n' "$MANIFEST_SHA256" | sha256sum --check --strict - && \
    sha256sum --check --strict SHA256SUMS && \
    test -s BLOOD-WEB-NOTICE.txt

WORKDIR /opt/openmsp
USER 10001:10001
RUN --network=none ["/opt/openmsp/openmsp", "verify-runtime"]
ENTRYPOINT ["/opt/openmsp/openmsp"]
CMD ["verify-runtime"]
