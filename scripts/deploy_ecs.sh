#!/usr/bin/env bash
set -euo pipefail

: "${AWS_REGION:?AWS_REGION is required}"
: "${ECS_CLUSTER:?ECS_CLUSTER is required}"
: "${ECS_SERVICE_ORCHESTRATOR:?ECS_SERVICE_ORCHESTRATOR is required}"
: "${ECS_SERVICE_DIALER:?ECS_SERVICE_DIALER is required}"
: "${ECS_SERVICE_SCHEDULER:?ECS_SERVICE_SCHEDULER is required}"

aws ecs update-service --cluster "$ECS_CLUSTER" --service "$ECS_SERVICE_ORCHESTRATOR" --force-new-deployment --region "$AWS_REGION"
aws ecs update-service --cluster "$ECS_CLUSTER" --service "$ECS_SERVICE_DIALER" --force-new-deployment --region "$AWS_REGION"
aws ecs update-service --cluster "$ECS_CLUSTER" --service "$ECS_SERVICE_SCHEDULER" --force-new-deployment --region "$AWS_REGION"

echo "ECS services deployment triggered"
