.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara1886 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara1886 demo

grafico:
	./bin/ara1886 grafico > assets/grafico.svg

serve:
	./bin/ara1886 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara1886 grafico > /tmp/ara1886-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1886-grafico-check.svg
	./bin/ara1886 demo > /dev/null
	./bin/ara1886 build exemplo/kit.json > /dev/null

clean:
	rm -rf target node_modules dist __pycache__ tools/__pycache__ bin/.ara1886-bin
	find . -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true
