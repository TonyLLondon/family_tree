#!/usr/bin/env bash
# Emit shell exports for CapSolver + DataImpulse (sticky CH) for Cloudflare managed challenges.
# Usage: eval "$(scripts/export_cloudflare_solver_env.sh)"
# Never commit or log stdout; keys stay in the shell environment only.

set -euo pipefail
REGION="${AWS_REGION:-eu-west-2}"
PREFIX="/mcp-bundle/fma-harvest"

ssm() {
  aws ssm get-parameter --name "$1" --region "$REGION" --with-decryption \
    --query Parameter.Value --output text 2>/dev/null || true
}

if [[ -z "${CAPSOLVER_API_KEY:-}" && -z "${BROWSER_FLEET_CAPSOLVER_API_KEY:-}" ]]; then
  KEY="$(ssm "${PREFIX}/capsolver_api_key")"
  if [[ -n "$KEY" && "$KEY" != "None" ]]; then
    printf 'export CAPSOLVER_API_KEY=%q\n' "$KEY"
  fi
fi

if [[ -z "${CAPSOLVER_CLOUDFLARE_PROXY:-}" ]]; then
  # CapSolver rejects DataImpulse gw.* dynamic DNS — prefer IPRoyal static host.
  IR_HOST="$(ssm "${PREFIX}/iproyal_proxy_host")"
  IR_PORT="$(ssm "${PREFIX}/iproyal_proxy_port")"
  IR_USER="$(ssm "${PREFIX}/iproyal_proxy_user")"
  IR_PASS="$(ssm "${PREFIX}/iproyal_proxy_password")"
  if [[ -n "$IR_HOST" && -n "$IR_PORT" && -n "$IR_USER" && -n "$IR_PASS" ]]; then
  IR_USER_FMT="${CAPSOLVER_PROXY_USER:-${IR_USER}_country-ch}"
    printf 'export CAPSOLVER_CLOUDFLARE_PROXY=%q\n' "${IR_HOST}:${IR_PORT}:${IR_USER_FMT}:${IR_PASS}"
  else
    HOST="$(ssm "${PREFIX}/dataimpulse_proxy_host")"
    PORT="$(ssm "${PREFIX}/dataimpulse_proxy_port")"
    USER="$(ssm "${PREFIX}/dataimpulse_proxy_user")"
    PASS="$(ssm "${PREFIX}/dataimpulse_proxy_password")"
    if [[ -n "$HOST" && -n "$PORT" && -n "$USER" && -n "$PASS" ]]; then
      USER_CH="${USER}__cr.ch"
      printf 'export CAPSOLVER_CLOUDFLARE_PROXY=%q\n' "${HOST}:${PORT}:${USER_CH}:${PASS}"
    fi
  fi
fi