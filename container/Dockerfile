FROM ghcr.io/dani-garcia/vaultwarden:1.38.0@sha256:56a42f2a8c00a9cdc4ba9e4bcbbe752799d2fa602544b380aa487ca1013ff950

ENV ROCKET_ADDRESS=0.0.0.0 \
    ROCKET_PORT=8080 \
    SIGNUPS_ALLOWED=false \
    UMASK=077

COPY --chmod=0755 patch-web-vault-retry.sh /patch-web-vault-retry.sh
RUN /patch-web-vault-retry.sh /web-vault && rm /patch-web-vault-retry.sh
LABEL io.buckyos.vaultwarden.client-fix="VW-CLIENT-001"

COPY --chmod=0755 buckyos-entrypoint.sh /buckyos-entrypoint.sh
ENTRYPOINT ["/buckyos-entrypoint.sh"]
CMD []
