.PHONY: tools test clean kind-mesh
tools:
	sh ../_engines/fetch.sh
test:
	python3 -m unittest discover -s tests -v
# Local check on a throwaway kind cluster with Istio (LOCAL_VALIDATION LV-06). Needs Docker, kind, kubectl;
# downloads istioctl (ISTIO_VERSION, default 1.32.0) into .generated/bin. KEEP=1 keeps the cluster afterwards.
kind-mesh:
	bash kind/lv06-mesh.sh
clean:
	rm -rf src/__pycache__ tests/__pycache__ .generated
