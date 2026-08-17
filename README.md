# GenAR-PADER

## AI-Assisted PADER Report Generation System

GenAR-PADER is a pharmacovigilance report generation pipeline designed to process Individual Case Safety Reports (ICSRs), perform deterministic safety analysis, and generate structured Periodic Adverse Drug Experience Report (PADER) sections.

The system currently supports deterministic report generation without requiring an external LLM API. LLM-based generation is designed as an optional layer and can be enabled when a valid API configuration is available.

---

## Features

- ICSR dataset loading from Excel/CSV
- Dataset validation
- Duplicate safety report detection
- Unique case identification
- Reporting period calculation
- Serious and non-serious case classification
- 15-day/expedited case analysis
- Adverse event/reaction frequency analysis
- Serious reaction analysis
- Monthly reporting trends
- Country distribution analysis
- Sex distribution analysis
- Age-group distribution
- Case-level listing
- Automated PADER section generation
- Automated report review
- TXT report generation
- Optional LLM integration

---

## Project Workflow

```text
ICSR Dataset
     |
     v
Dataset Loader
     |
     v
Dataset Validation
     |
     v
Case Identification
     |
     v
Deterministic Safety Analysis
     |
     +----------------------+
     |                      |
     v                      v
Seriousness Analysis    15-Day Alert Analysis
     |
     +----------------------+
     |
     v
Reaction / Trend / Demographic Analysis
     |
     v
PADER Report Generator
     |
     v
Report Review
     |
     v
Generated PADER Report