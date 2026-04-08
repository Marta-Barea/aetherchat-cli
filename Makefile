COMPOSE = docker compose
SERVICE = app

.PHONY: build up run down logs shell

build:
	$(COMPOSE) build

up:
	$(COMPOSE) up

run:
	$(COMPOSE) run --rm $(SERVICE)

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f $(SERVICE)

shell:
	$(COMPOSE) run --rm $(SERVICE) sh