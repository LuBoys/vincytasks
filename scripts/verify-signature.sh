#!/usr/bin/env bash
set -euo pipefail

IMAGE="${1:?Indique une image avec son digest}"
SIGNING_REF="${2:?Indique la branche ou le tag utilise}"
IDENTITY="${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/.github/workflows/cd.yml@${SIGNING_REF}"

cosign verify \
  --certificate-identity "$IDENTITY" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  "$IMAGE" > /dev/null
echo "Signature verifiee pour $IMAGE"
