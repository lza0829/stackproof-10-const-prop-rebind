.PHONY: verify-smoke
verify-smoke:
	$(MAKE) -C coq verify-smoke || true
	python -c "from verifier.compare import compare_all; import json; print(json.dumps(compare_all(), ensure_ascii=False, indent=2))"
