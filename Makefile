# Shortcuts for the Python side. Run from the repository root.
PY = ml/.venv/bin/python
RUN = PYTHONPATH=ml/src $(PY)
STUDS ?= 16
TESTS = ml/test/test_one_photo.py ml/test/test_mesh_voxel.py ml/test/test_brick_optimizer.py ml/test/test_brickification.py

.PHONY: help setup test viewer bricks photo diagrams up down

help:
	@echo "make setup                       Python 3.11 environment in ml/.venv (needs uv)"
	@echo "make test                        pipeline tests"
	@echo "make viewer                      brick viewer on http://localhost:8765"
	@echo "make bricks GLB=model.glb        3D model -> bricks and parts list (STUDS=16|20|24)"
	@echo "make photo PHOTO=house.jpg       house photo -> 3D model -> bricks and parts list"
	@echo "make diagrams                    redraw the Developer's Manual diagrams"
	@echo "make up / make down              start / stop the website and ML service in Docker"

setup:
	cd ml && uv sync --python 3.11

test:
	$(RUN) -m pytest $(TESTS)

viewer:
	$(RUN) ml/tools/viewer/serve.py

bricks:
	@test -n "$(GLB)" || (echo "usage: make bricks GLB=path/to/model.glb [STUDS=16]"; exit 1)
	$(RUN) ml/scripts/glb_to_bricks.py $(GLB) --studs $(STUDS) --hollow 2 --catalog optimized-20

photo:
	@test -n "$(PHOTO)" || (echo "usage: make photo PHOTO=path/to/house.jpg [STUDS=16]"; exit 1)
	$(RUN) ml/scripts/photo_to_bricks.py $(PHOTO) --studs $(STUDS)

diagrams:
	python3 docs/diagrams/make.py
	sh docs/diagrams/render.sh

up:
	docker compose up --build

down:
	docker compose down
