#!/usr/bin/env bash
set -uo pipefail

TARGET_DIR="${1:-environments/prod}"
ENV_NAME="${2:-prod}"

cd "${TARGET_DIR}" || exit 1
terraform init -input=false >/dev/null

set +e
terraform plan -detailed-exitcode -input=false -no-color > drift.plan.txt
EXIT_CODE=$?
set -e

case "${EXIT_CODE}" in
  0)
    echo "[OK] Zero configuration drift detected in ${ENV_NAME}."
    exit 0
    ;;
  1)
    echo "[ERROR] Terraform plan failed while checking drift in ${ENV_NAME}."
    cat drift.plan.txt
    exit 1
    ;;
  2)
    echo "[ALERT] Configuration drift detected in ${ENV_NAME}!"
    cat drift.plan.txt
    if [[ -n "${ALERT_WEBHOOK_URL:-}" ]]; then
      curl -s -X POST -H "Content-Type: application/json" \
        -d "{\"text\":\"Terraform drift detected in environment: ${ENV_NAME}\"}" \
        "${ALERT_WEBHOOK_URL}" >/dev/null
    fi
    exit 2
    ;;
  *)
    echo "[ERROR] Unexpected exit code: ${EXIT_CODE}"
    exit "${EXIT_CODE}"
    ;;
esac
