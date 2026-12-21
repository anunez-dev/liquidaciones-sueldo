.PHONY: setup dev test

setup:
	cd backend && uv sync

dev:
	cd backend && uv run litestar run --reload

test:
	cd backend && uv run pytest
