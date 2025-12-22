# 📊 Financial Data Engineering Pipeline

![GitHub Actions](https://img.shields.io/github/actions/workflow/status/oyafemi2/Financial_Data_Pipeline/tree/main/.github/workflows/daily-etl.yml?label=ETL%20Pipeline)
![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A production-ready data pipeline built entirely on GitHub, demonstrating modern data engineering practices.

## 🚀 Features

- **Automated ETL**: Daily extraction of stock and cryptocurrency data
- **GitHub Actions**: Fully automated CI/CD pipeline
- **Data Quality**: Automated testing and validation
- **Version Control**: All data changes tracked in Git
- **Reporting**: Automated markdown and JSON reports

## 🏗️ Architecture

GitHub Actions (Scheduler)
↓
Data Extraction (APIs)
↓
Data Transformation (Cleaning, Calculations)
↓
Data Storage (CSV files in repo)
↓
Quality Checks & Reporting


## 📁 Project Structure

financial-data-pipeline/
├── .github/workflows/ # GitHub Actions pipelines
├── src/ # ETL source code
├── data/ # Raw and processed data
├── tests/ # Data quality tests
└── docs/ # Documentation


## 🛠️ Setup & Usage

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/financial-data-pipeline.git
   cd financial-data-pipeline

2. **Create virtual environment**
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

3. **Install dependencies**
   pip install -r requirements.txt
   
5. **Run the pipeline locally**
   python src/main.py
