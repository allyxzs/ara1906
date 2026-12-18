.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara1906 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1906 demo
grafico:
	./bin/ara1906 grafico assets/grafico.svg
serve:
	./bin/ara1906 serve
assets:
	python3 tools/make_assets.py
check: test
	true
	./bin/ara1906 grafico /tmp/ara1906-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1906-grafico-check.svg
	./bin/ara1906 demo > /dev/null
	./bin/ara1906 analyze exemplo/fermentos.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
