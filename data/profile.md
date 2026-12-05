# Arun Prakash

Cloud DevOps Platform Engineer and AI Engineer in Cologne. Cloud platforms on
AWS (~9 years), Azure, and GCP; CI/CD, IaC, GitOps, FinOps; production AI.
Strong hands-on Kubernetes (200+ clusters) and Python, Java, and Go.
17 years in IT (~8 years Java backends at Cognizant before cloud/platform).
English fluent, German B1. Permanent residency. 3x AWS certified.
Open to senior platform, DevOps, SRE, cloud, AI infra, and LLMOps roles in Germany.

## Contact

Email: arunr7787@gmail.com
LinkedIn: https://www.linkedin.com/in/arun7787
GitHub: https://github.com/arunr7787

## Summary

Designs and operates AWS platforms, DevOps delivery systems, Kubernetes
fleets, and AI services in production.

AWS — ~9 years multi-account platforms on high-profile programmes (OEM,
Infosys enterprise/~$50M, XConf AI on ECS); Azure (~1 yr) and GCP production.
DevOps — GitHub Actions + ARC, GitOps, Backstage, Terragrunt, policy-as-code,
FinOps (~$1M/yr), tech lead of 10, DORA-minded delivery.
Kubernetes — 200+ cluster fleets, Argo CD ApplicationSets, Cluster API,
vCluster, Karpenter, etcd ops, Prometheus/Thanos, on-call and zone recovery.
AI engineering — LLMOps, agentic coding (cloud/local agents, local LLMs,
mobile-driven remote deploy), MCP, RAG, LangGraph, production interfaces.
Coding — hands-on Python (FastAPI, agents, Lambdas, automation),
Go (event-driven Lambdas on AWS), and
Java (~8 years enterprise backends at Cognizant). Still writes and deploys
production services and interfaces himself.

## Coding

Python is the primary language for new services and AI work: FastAPI APIs and
workers, RAG pipelines, LangGraph-style agents, MCP bridges, AWS Lambda
handlers, and the Hetzner trading/AI stack end to end.
Go in 2023 for an automotive integration layer on AWS: API Gateway, validation
Lambdas fanning out to SQS, consumer Lambdas updating downstream systems;
idempotent handlers, DLQs, per-function IAM, and a Vault auth Lambda.
Java: roughly eight years of production backends at Cognizant — multithreading,
testable services, builds other teams inherited. That foundation still matters
when debugging applications on the platforms he runs.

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
templates, etcd backups every 15 minutes with restore drills, the restart
order automated as a runbook, and quarterly zone-failure game days. Actions closed within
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

## DevOps

Standard GitHub Actions platform with reusable workflows, Trivy/Checkov, ECR
SHA tags, OIDC to AWS. Self-hosted ARC runners on Kubernetes. Argo CD GitOps
for apps; Terraform plan-in-PR / apply-on-merge for infra; Terragrunt for
multi-account trees. Backstage / Service Catalog self-service. FinOps tags,
Kubecost, Infracost, Budgets. Gatekeeper and Checkov policy-as-code. DORA
instrumentation (e.g. Sleuth) used to cut lead time via ARC and pipeline splits.
Tech lead of a 10-person infra team at Thoughtworks.

## Kubernetes

Fleet of 200+ clusters (physical + vCluster) on an energy data platform.
Argo CD ApplicationSets, sync waves, AppProjects. Cluster API for physical
clusters; vCluster sandboxes via CLI/PR with OIDC kubeconfigs and TTL cleanup.
Karpenter NodePools on EKS (general, GPU, Spot). Cilium, cert-manager,
ingress-nginx or AWS LB Controller. Prometheus, Grafana, Thanos. etcd backup
and restore under incident load. See Reliability section for zone power-loss.

Zero-downtime EKS migration pattern: parallel Terraform cluster, dual-run from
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

Cloud / DevOps tech lead, automotive platform, Aug 2023–2025.
Took over a major platform project, hands-on across AWS and CI/CD (GitHub Actions, ARC runners).
Led 10-person infra team. Zero-downtime EKS + RDS migration of ~30 services.
Backstage, Karpenter, Vault, FinOps.

AWS networking and Go Lambdas, automotive, 2023.
Transit Gateway and Direct Connect for hybrid connectivity; event-driven Go Lambdas.

EKS infrastructure in Terraform, automotive, 2022.
EKS-based AWS infrastructure for production applications.

## Earlier career

Infosys cloud architect / DevOps, 2017–2022: ECS/EKS, Terraform, CI/CD; $50M deal solutioning.
Cognizant Java backend, 2009–2017.

## Skills

AWS & DevOps (~9 years): EKS, ECS, VPC, Transit Gateway, Direct Connect, IAM/IRSA, RDS, Lambda, Terraform/Terragrunt,
GitHub Actions, Argo CD, Helm, Karpenter, multi-account.
Azure (~1 year production): AKS, Azure DevOps Pipelines, Azure AI Foundry.
GCP (production): GKE, Cloud Run, Cloud Storage.
Kubernetes at scale: fleet ops, GitOps, Prometheus, Grafana, Thanos, Vault, RBAC, network policy.
AI infra & LLMOps: GPU/on-prem LLMs, DGX-class / high-end NVIDIA capacity, Bedrock,
OpenAI, Claude, Grok, Cursor, Claude Code, LangGraph, Langfuse, pgvector, RAG,
agents, FastAPI, MCP, guardrails; remote agentic coding and deploy from mobile.
Languages: hardcore hands-on Python (FastAPI, agents, Lambdas, automation),
Go (event-driven Lambdas on AWS),
Java (~8 years Cognizant enterprise backends), plus shell.

## Certifications

AWS Certified DevOps Engineer – Professional.
AWS Certified Solutions Architect – Associate.
AWS Certified Developer – Associate.

## Education

B.E., Anna University, Tamil Nadu, 2004–2008.
