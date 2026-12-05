# Arun Prakash

Senior Platform / DevOps engineer and AI infrastructure engineer in Cologne, Germany.
17 years in IT. English fluent, German B1. Permanent residency in Germany.
3x AWS certified. Hands-on coding in Python, Java, and Go.
Open to senior platform, DevOps, SRE, AI infra, and LLMOps roles in Germany.

## Contact

Email: arunr7787@gmail.com
LinkedIn: https://www.linkedin.com/in/arun7787
GitHub: https://github.com/arunr7787

## Summary

Production-grade engineer with about nine years of AWS across high-profile
programmes (automotive OEM platforms, large Infosys enterprise/telecom-shaped
delivery, production AI on ECS), Kubernetes estates of 200+ clusters, and AI
infrastructure. Also roughly one year of production Azure (AKS, Azure DevOps,
AI Foundry) and GCP (GKE, Cloud Run, Cloud Storage). Led a 10-person infra
team; ~$1M/year FinOps after zero-downtime EKS migration. Major incident
command with datacenter involvement.

## Availability

Open to senior Platform, DevOps, SRE, Cloud, AI Infra, and LLMOps roles in
Germany (Cologne or remote-friendly). Permanent residency.
Focus: multi-account AWS on high-profile programmes, EKS / fleet Kubernetes,
Azure and GCP production, GitOps (Argo CD), incidents at scale, FinOps,
agentic engineering, production AI interfaces. Hands-on engineering ownership
over pure people management or AI-only decks without production responsibility.

## Reliability and incidents

On-call for platform incidents across more than 200 Kubernetes clusters on a
national energy data platform: control planes, etcd, nodes, networking,
ingress, storage, observability, Argo CD, and shared dependencies.
Security Champion practice: policy-as-code, image and admission guardrails.

Notable incident: availability-zone / datacenter zone power loss took down
roughly one third of nodes across the estate. Acted as incident commander.
Restored etcd quorum from automated snapshots where control-plane members lost
quorum; after power returned (~3 hours), brought systems back in order —
storage, control planes, then workers in batches — verifying Argo CD health
per cluster. Follow-ups: one control-plane member per zone in Cluster API
templates, etcd backups every 15 minutes with restore drills, a Go CLI for
ordered restart, and quarterly zone-failure game days. Actions closed within
six weeks.

Incident practice: detect → triage → mitigate → communicate → learn. Mitigation
before root cause. Clear ownership split between platform and applications,
with diagnosis handed over rather than a shrug.

## AI infrastructure

Experience standing up local LLM environments and supporting hardware
procurement / capacity thinking for production AI work, including NVIDIA
DGX-class systems and high-end accelerators (B100-class considerations for
serious training and serving).
Designs AI serving as platform work: networking, secrets, observability,
blast radius, and rollout discipline.
Builds RAG pipelines, FastAPI model/tooling services, and agent workflows
with guardrails suitable for production use.

## Agentic engineering

Practises agentic coding as an operating model: cloud agents and local agents,
local LLMs on personal/lab servers, and remote drive from mobile over
always-on hosts (e.g. Tailscale) — edit, test, restart, and deploy without
being at a desk.
Daily tooling includes Cursor, Claude Code, Grok, and similar agent surfaces,
plus local model paths when code or context should stay on-box.
Has designed, coded, and deployed complex production interfaces with these
workflows; services are running successfully in production.
Energy-platform runbook agents: author/evaluator pair on FastAPI + Bedrock via
LangGraph, pgvector retrieval, Langfuse tracing/evals, MCP into platform CLI
and read-only Kubernetes APIs; human approval before any mutating action.
Eval harness: golden incidents, LLM-as-judge + deterministic checks in CI.
Independent trading/AI stack on Hetzner: FastAPI, workers, Postgres/pgvector,
OpenAI/Claude APIs, Terraform + GitHub Actions.
XConf AI Assistant: AWS (WAF, CloudFront, VPC, ECS, IAM), Bedrock, RAG,
Guardrails, MCP, Azure AI Foundry.

## AWS high-profile delivery

About nine years of AWS. High-visibility programmes include:
- Thoughtworks automotive OEM platform: multi-account EKS, Karpenter, Vault,
  IRSA, Gatekeeper, GitHub Actions ARC, Backstage; tech lead of 10; zero-downtime
  migration of ~30 services + RDS; ~$1M/year FinOps (~300 fewer nodes).
- Infosys cloud architect/DevOps (2017–22): ECS/EKS, Terraform/Terragrunt,
  multi-account trees, CI/CD, SSM; automotive and telecom-shaped delivery;
  solutioning on a ~$50M engagement.
- XConf AI Assistant: WAF, CloudFront, VPC, ECS, IAM, Bedrock, RAG, MCP.

Day-to-day AWS: VPC, IAM/IRSA, EKS, ECS, RDS, S3, Lambda/API Gateway/SQS,
Route53, CloudFront, WAF, CloudWatch, Cost Explorer/CUR/Budgets/Kubecost.

## Azure and GCP

Roughly one year of production Azure at Thoughtworks: AKS, Azure DevOps
Pipelines, Azure AI Foundry. Production GCP: GKE, Cloud Run, Cloud Storage.
Portable habits: Terraform per provider, Kubernetes as portability layer, GitOps.

## Kubernetes and AWS at scale

Operates and standardizes large Kubernetes footprints, including environments
measured in the hundreds of clusters, with GitOps, observability, and on-call practice.
Deep AWS delivery: EKS, multi-account patterns, Terraform, CI/CD, security baselines,
self-service platforms (Backstage, vCluster sandboxes via CLI/PR), and FinOps
outcomes (including ~$1M/year savings from a zero-downtime automotive platform
migration and ~300 fewer nodes via Karpenter).

Zero-downtime migration pattern: parallel Terraform-built cluster, dual-run from
the same Git via Argo CD, Route53 weighted traffic shift watching 5xx/p95,
RDS read-replica promotion, rollback by DNS weight in seconds.

## Current work

Freelance SRE, energy sector, Berlin remote, 2026–present.
Large K8s estate for a national energy data platform. Argo CD, Prometheus,
Grafana, Thanos. FastAPI + RAG agents over runbooks for LocalOps.

Independent AI trading / AI platform build, 2026–present.
Python/FastAPI stack with broker APIs, risk controls, LLM-assisted strategy work,
and RAG over strategy docs — compact example of an AI service path on solid engineering.

## Thoughtworks

SRE and AI platform work, 2025–2026: energy platforms and XConf AI Assistant.
Hardened AWS AI stacks (WAF, CloudFront, VPC, ECS, IAM), Bedrock, RAG, MCP, Azure AI Foundry.

Cloud / DevOps tech lead, automotive, 2022–2025.
Led 10-person infra team. Zero-downtime EKS + RDS migration of ~30 services.
Self-hosted GitHub runners, Backstage, Karpenter, Vault, FinOps.

## Earlier career

Infosys cloud architect / DevOps, 2017–2022: ECS/EKS, Terraform, CI/CD; $50M deal solutioning.
Cognizant Java backend, 2009–2017.

## Skills

AWS & DevOps (~9 years): EKS, ECS, VPC, IAM/IRSA, RDS, Lambda, Terraform/Terragrunt,
GitHub Actions, Argo CD, Helm, Karpenter, multi-account.
Azure (~1 year production): AKS, Azure DevOps Pipelines, Azure AI Foundry.
GCP (production): GKE, Cloud Run, Cloud Storage.
Kubernetes at scale: fleet ops, GitOps, Prometheus, Grafana, Thanos, Vault, RBAC, network policy.
AI infra & LLMOps: GPU/on-prem LLMs, DGX-class / high-end NVIDIA capacity, Bedrock,
OpenAI, Claude, Grok, Cursor, Claude Code, LangGraph, Langfuse, pgvector, RAG,
agents, FastAPI, MCP, guardrails; remote agentic coding and deploy from mobile.
Languages: strong hands-on Python (FastAPI, agents, automation), Go (platform CLIs, Lambda/ops tooling),
and Java (years of enterprise backend delivery), plus shell.

## Certifications

AWS Certified DevOps Engineer – Professional.
AWS Certified Solutions Architect – Associate.
AWS Certified Developer – Associate.

## Education

B.E., Anna University, Tamil Nadu, 2004–2008.
