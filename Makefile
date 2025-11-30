# Stock Market Analytics - Makefile
# Team: Puru Saluja, Vasu Singh, Rupesh Sasmal

.PHONY: help install test clean data features analysis models pipeline reports

help:
	@echo "Stock Market Analytics - Available Commands:"
	@echo ""
	@echo "  install     Install dependencies"
	@echo "  test        Run unit tests" 
	@echo "  clean       Clean temporary files"
	@echo "  data        Run data collection"
	@echo "  features    Run feature engineering"
	@echo "  analysis    Run descriptive analysis"
	@echo "  models      Run predictive modeling"
	@echo "  pipeline    Run complete pipeline"
	@echo "  reports     Generate reports"
	@echo ""

install:
	pip install -r requirements.txt
	
test:
	python -m pytest tests/ -v --cov=src

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.tmp" -delete
	find . -type f -name "*.temp" -delete

data:
	python -m src.data.data_collector

features:  
	python -m src.features.feature_engineering

analysis:
	python -m src.analysis.correlation_analysis
	python -m src.analysis.clustering
	python -m src.analysis.outlier_detection

models:
	python -m src.models.classification
	python -m src.models.regression

pipeline:
	python run_pipeline.py

reports:
	python -m src.visualization.generate_reports

# Development commands
format:
	black src/ tests/
	
lint:
	flake8 src/ tests/

type-check:
	mypy src/

dev: format lint type-check test
