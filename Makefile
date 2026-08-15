.PHONY: up down logs restart test test-front migrate shell db-shell clean test-contracts compile-contracts deploy-contracts contract-console redeploy verify verify-endpoints full-check test-all test-backend test-frontend ci

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f

restart:
	docker compose down && docker compose up --build -d

test:
	docker compose exec backend pytest -v --tb=short

test-front:
	docker compose exec frontend npm test -- --run

migrate:
	docker compose exec backend alembic upgrade head

shell:
	docker compose exec backend bash

db-shell:
	docker compose exec postgres psql -U $${POSTGRES_USER:-blockdiploma} -d $${POSTGRES_DB:-blockdiploma}

clean:
	docker compose down -v

test-contracts:
	docker compose run --rm --no-deps deployer npx hardhat test

compile-contracts:
	docker compose run --rm --no-deps deployer npx hardhat compile

deploy-contracts:
	docker compose up deployer

contract-console:
	docker compose exec blockchain npx hardhat console --network localhost

redeploy:
	docker compose up --build --force-recreate deployer

verify: up
	@echo "Waiting for services to start..."
	@sleep 15
	@echo ""
	@echo "=== Checking Backend Health ==="
	@curl -sf http://localhost/api/v1/health && echo " [OK]" || echo " [FAIL]"
	@echo ""
	@echo "=== Checking Backend Ready ==="
	@curl -sf http://localhost/api/v1/ready && echo " [OK]" || echo " [FAIL]"
	@echo ""
	@echo "=== Checking Frontend ==="
	@curl -sf http://localhost/ -o /dev/null && echo "Frontend responding [OK]" || echo "Frontend [FAIL]"
	@echo ""
	@echo "=== Checking Blockchain ==="
	@curl -sf http://localhost:8545 -X POST -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' -o /dev/null && echo "Blockchain [OK]" || echo "Blockchain [FAIL]"
	@echo ""
	@echo "=== All Checks Complete ==="

test-all:
	docker compose exec backend pytest -v --tb=short
	docker compose exec frontend npm test -- --run

test-backend:
	docker compose exec backend pytest -v --tb=short

test-frontend:
	docker compose exec frontend npm test -- --run

ci: clean up verify test-all
	@echo "=== CI Pipeline Complete ==="

verify-endpoints:
	docker compose exec backend bash /app/scripts/verify.sh

full-check: up
	@echo "Waiting for services to start..."
	@sleep 20
	$(MAKE) verify-endpoints
	$(MAKE) test-backend
	$(MAKE) test-frontend
	@echo "=== Full Check Complete ==="
