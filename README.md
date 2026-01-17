# Churn Analytics as a Service (CaaS)

**A production-grade SaaS analytics platform for churn, retention, survival analysis, and LTV estimation.**

This repository implements a PostgreSQL-backed analytics service that treats **churn as a decision problem**, not a reporting exercise. Metrics are defined SQL-first, modeled conservatively, and delivered through an authenticated API.

The system is intentionally designed to mirror how **product data science teams at companies like Google, Netflix, Apple, and Canonical** build internal churn and retention platforms.

---

## 🎯 Problem Statement

As subscription products scale, teams must answer:

* How many users are churning — and *when*?
* Which segments (plan, country, device) are most at risk?
* How does retention decay over time?
* What is the expected lifetime value (LTV) of a user?
* How confident are we in these estimates?

These are **strategic questions** that require clear definitions, statistical rigor, and reproducible computation.

---

## 🧠 Design Principles

* **SQL-first metrics** – transparent, auditable, and reviewable
* **PostgreSQL as source of truth** – real analytics storage
* **Explicit churn definitions** – no hidden assumptions
* **Batch-first analytics** – deterministic and replayable
* **Survival analysis** – models time-to-churn directly
* **API delivery** – analytics as a product
* **Minimal abstractions** – clarity over cleverness

---

## 🏗️ Architecture

```
Clients / Products
        │
        ▼
Authenticated FastAPI Service
        │
        ▼
PostgreSQL (users, subscriptions, events)
        │
        ▼
SQL Metrics + Python Analytics
        │
        ▼
Churn · Retention · Survival · LTV
```

Kubernetes is used as an **execution substrate** for batch analytics jobs, keeping heavy computation isolated from online services.

---

## 📁 Repository Structure

```
churn-analytics-saas/
├── api/                 # FastAPI service
├── db/                  # PostgreSQL schema
├── sql/                 # SQL-first metrics
├── src/
│   ├── analytics/       # Churn, survival, Bayesian, LTV models
│   └── ingestion/       # Data ingestion utilities
├── docker/              # Containerization
├── k8s/                 # Kubernetes batch jobs
├── reports/             # Executive-facing summaries
└── tests/               # Metric validation tests
```

Each directory has a **single, clear responsibility**, mirroring internal data platforms.

---

## 📊 Metrics Implemented

### Churn Rate

* Time-bounded
* Correct denominator (active users at period start)
* Segmentable by plan, country, device

### Retention Cohorts (Netflix-style)

* Cohort = signup month
* Monthly active users since signup
* Supports retention curve visualization

### Survival Analysis

* Kaplan–Meier survival curves
* Hazard rate estimation
* Proper handling of censoring

### Bayesian Survival Modeling

* Quantifies uncertainty in time-to-churn
* Suitable for decision-making under uncertainty

### Lifetime Value (LTV)

* Survival-based expected lifetime
* LTV = expected lifetime × ARPU

---

## 🔐 API Authentication

All metric endpoints are protected via **API key authentication**.

Example header:

```
X-API-Key: <your_api_key>
```

This reflects real SaaS delivery constraints without overengineering.

---

## ▶️ Running the Platform

### Local API

```bash
uvicorn api.main:app --reload
```

### Docker (API + PostgreSQL)

```bash
docker-compose up --build
```

### Kubernetes (Batch Analytics)

```bash
kubectl apply -f k8s/churn-analytics-job.yaml
kubectl logs job/churn-analytics-job
```

---

## 🧾 Churn Definition

A user is considered **churned** if:

* Their subscription has a non-null `end_date`

Churn Rate:

```
churned_users / active_users_at_period_start
```

This avoids bias from mid-period signups and aligns with SaaS best practices.

---

## 📈 Executive Output

The platform supports executive-level insights including:

* Overall churn rate
* Segment-level churn risk
* Retention decay over time
* Survival probabilities
* Estimated customer lifetime value

See:

```
reports/executive_summary.md
```

---

## ⚠️ Data Disclaimer

All data used in this repository is **synthetically generated** and safe for public use.

---

## 🧠 What This Project Signals

This repository demonstrates:

* Product-focused data science
* Strong SQL and analytics engineering
* Survival and Bayesian modeling
* Revenue-aware metrics (LTV)
* API-first analytics delivery
* Production readiness (Docker, Kubernetes)
* Clear written communication

It is intentionally designed to resemble an **internal churn analytics service**, not a tutorial or notebook collection.

---

## 📌 Final Note

> **Good churn analytics is about preventing bad decisions, not just reporting numbers.**

This project prioritizes clarity, correctness, and decision safety — the same principles used by top-tier product teams.
