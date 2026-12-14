# DevSecOps Automation Pipeline Framework

[![Azure DevOps](https://img.shields.io/badge/Azure%20DevOps-YAML%20Templates-0078D7?style=for-the-badge&logo=azuredevops&logoColor=white)](#architecture--pipeline-flow)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-OIDC%20Reusable-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](#architecture--pipeline-flow)
[![Shift-Left Security](https://img.shields.io/badge/Security-Checkov%20%7C%20Trivy%20%7C%20Gitleaks-10B981?style=for-the-badge&logo=shield&logoColor=white)](#pipeline-stages)
[![Infracost](https://img.shields.io/badge/FinOps-Infracost%20Gates-8B5CF6?style=for-the-badge)](#pipeline-stages)

Enterprise **DevSecOps CI/CD Pipeline Framework** for **Azure DevOps** and **GitHub Actions**, implementing passwordless OIDC authentication, automated IaC validation, shift-left security scanning, FinOps cost estimation gates, manual approval promotions, and scheduled infrastructure drift detection.

---

## Architecture & Pipeline Flow

```mermaid
flowchart LR
    Commit["PR / Push to Main"] --> Validate["Stage 1: Validate<br/>fmt + validate + tflint"]
    Validate --> SecScan["Stage 2: Security Scan<br/>Checkov + Trivy + Gitleaks"]
    SecScan --> CostEst["Stage 3: Cost Estimation<br/>Infracost PR Diff + Budget Gate"]
    CostEst --> Approval{"Environment<br/>Approval Gate"}
    Approval -->|"Approved"| Apply["Stage 4: Apply<br/>Saved tfplan + Remote State Lock"]
    Apply --> Drift["Stage 5: Drift Detection<br/>Scheduled Nightly Plan + Alerting"]
```

---

## Repository Structure

```text
devsecops-automation-pipeline-framework/
├── templates/
│   ├── azure-pipelines-orchestrator.yml   # Master Azure DevOps multi-stage orchestrator
│   └── github-actions-orchestrator.yml    # Master GitHub Actions OIDC workflow
├── stages/
│   ├── validate/
│   │   └── terraform-validate.yml         # Formatting, syntax & TFLint checks
│   ├── security-scan/
│   │   └── iac-sast-scan.yml              # Checkov, Trivy IaC & Gitleaks secret scan
│   ├── cost-estimation/
│   │   └── infracost-pr-comment.yml       # FinOps monthly delta & budget threshold check
│   ├── apply/
│   │   └── terraform-apply-gated.yml      # Gated plan/apply with artifact verification
│   └── drift-detection/
│       └── scheduled-drift-check.yml      # Cron drift detection & webhook notification
├── scripts/
│   ├── check_drift.sh                     # Exit-code-aware Terraform drift evaluator
│   └── evaluate_policy_gate.py            # Python quality & FinOps gate evaluator
├── .gitignore
├── LICENSE
└── README.md
```

---

## Pipeline Stages

| Stage | Tools Used | Gate Criteria |
| :--- | :--- | :--- |
| `validate` | `terraform fmt`, `terraform validate`, `tflint` | Zero syntax or lint errors |
| `security-scan` | `checkov`, `trivy`, `gitleaks` | Zero `CRITICAL` / `HIGH` findings or leaked secrets |
| `cost-estimation` | `infracost`, `evaluate_policy_gate.py` | Monthly delta within environment budget threshold |
| `apply` | `terraform apply`, Azure Environment Gate | Manual CAB/Lead approval on `uat` and `prod` |
| `drift-detection` | `terraform plan -detailed-exitcode`, `check_drift.sh` | Exit code `2` triggers Slack/Teams incident alert |

---

## Quick Start

### 1. Use in Azure DevOps
Reference the master orchestrator template from your landing zone repository:

```yaml
resources:
  repositories:
    - repository: pipeline-templates
      type: github
      name: pankajyadav-devsecops/devsecops-automation-pipeline-framework
      endpoint: github-service-connection

extends:
  template: templates/azure-pipelines-orchestrator.yml@pipeline-templates
  parameters:
    environment: prod
    workingDirectory: environments/prod
    monthlyCostLimitUsd: 500
```

### 2. Run Gate Evaluator Locally

```bash
python scripts/evaluate_policy_gate.py \
  --trivy-report trivy-results.json \
  --infracost-report infracost-report.json \
  --max-monthly-delta 500
```
