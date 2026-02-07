# ----------------------------------------
# Project: Customer Support Analytics Lakehouse
# ----------------------------------------

PROJECT_NAME=support-analytics-lakehouse
COMPOSE=docker compose
API=http://localhost:8000
TICKETS?=20000

.PHONY: help up down build reset logs status pipeline clean

help:
	@echo ""
	@echo "Available commands:"
	@echo "  make up             -> Start all services"
	@echo "  make build          -> Build containers"
	@echo "  make pipeline       -> Run end-to-end data pipeline"
	@echo "  make status         -> Check API + services"
	@echo "  make logs           -> Tail logs"
	@echo "  make down           -> Stop services"
	@echo "  make reset          -> Full reset (containers + volumes)"
	@echo "  make clean          -> Remove generated lakehouse data"
	@echo ""

# Build images
build:
	$(COMPOSE) build

# Start stack
up:
	$(COMPOSE) up -d

# Stop stack
down:
	$(COMPOSE) down

# View logs
logs:
	$(COMPOSE) logs -f

# Run full pipeline
pipeline:
	@echo "Running pipeline with $(TICKETS) tickets..."
	curl -X POST "$(API)/run-pipeline?n_tickets=$(TICKETS)" || true
	@echo ""
	@echo "Pipeline complete."

# Quick health/status check
status:
	@echo "API health:"
	curl -s "$(API)/health" || true
	@echo ""
	@echo "SLA KPI preview:"
	curl -s "$(API)/kpi/sla?limit=5" || true
	@echo ""

# Reset everything (⚠ destructive)
reset:
	$(COMPOSE) down -v
	rm -rf data/bronze/*
	rm -rf data/silver/*
	rm -rf data/samples/*
	@echo "Environment fully reset."

# Clean only lakehouse data
clean:
	rm -rf data/bronze/*
	rm -rf data/silver/*
	rm -rf data/samples/*
	@echo "Lakehouse data cleaned."
