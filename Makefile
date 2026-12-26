TECTONIC ?= tectonic

.PHONY: all clean

all:
	./scripts/build.sh "$(TECTONIC)"

clean:
	find prove/scritti laboratorio -maxdepth 2 -type f \( -name '*.aux' -o -name '*.log' -o -name '*.out' -o -name '*.toc' \) -delete
	rm -f prove/raccolta-testi.pdf prove/raccolta-soluzioni.pdf prove/raccolta-completa.pdf
