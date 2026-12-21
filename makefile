setup:
	cd backend && uv sync

dev: 
	cd backend && uv run litestar run --reload