# Shared build targets for the font family repos (googlefonts-project-template layout).
# Written to .font-tools.mk by `font-tools makefile` from the font-tools version pinned in
# requirements.txt. Do not edit the copy; change font-tools and bump the pin.
#
# The including Makefile defines:
#   FAMILY           family name, e.g. Vektra
#   SOURCES          files that trigger a rebuild
#   GF_FONTS         fonts checked with the googlefonts profile
#   UNIVERSAL_FONTS  extra fonts checked with the universal profile (may be empty)
#   FONT_VENV        build venv (absolute path)
#   FONT_QA_VENV     FontBakery venv (absolute path)

export FONT_VENV

build: build.stamp

build.stamp: $(FONT_VENV)/touchfile $(SOURCES)
	rm -rf fonts
	./sources/build.sh && touch build.stamp

# fontspector fails the target on any FAIL or ERROR (after writing every report).
# googlefonts/repo/dirname_matches_nameid_1 is skipped: it expects the google/fonts
# layout (ofl/<family>/), which a family's own repo (fonts/ttf/) never matches.
FONTSPECTOR_GF_ARGS = --profile googlefonts -x googlefonts/repo/dirname_matches_nameid_1 -e fail -l warn --full-lists --succinct
FONTSPECTOR_UNIVERSAL_ARGS = --profile universal -e fail -l warn --full-lists --succinct

test: build.stamp
	which fontspector || (echo "fontspector not found. Please install it with 'cargo binstall fontspector'." && exit 1)
	mkdir -p out/ out/fontspector
	status=0; \
	for f in $(GF_FONTS); do n=$$(basename $$f .ttf); fontspector $(FONTSPECTOR_GF_ARGS) --html out/fontspector/$$n-report.html --ghmarkdown out/fontspector/$$n-report.md --badges out/badges $$f || { status=1; echo "::error file=sources/config.yaml,title=fontspector failures::fontspector reported FAILs or ERRORs in $$n. See the report."; }; done; \
	for f in $(UNIVERSAL_FONTS); do n=$$(basename $$f .ttf); fontspector $(FONTSPECTOR_UNIVERSAL_ARGS) --html out/fontspector/$$n-report.html --ghmarkdown out/fontspector/$$n-report.md $$f || { status=1; echo "::error title=fontspector failures::fontspector reported FAILs or ERRORs in $$n. See the report."; }; done; \
	exit $$status

$(FONT_QA_VENV)/touchfile: requirements-qa.txt
	test -d $(FONT_QA_VENV) || python3 -m venv $(FONT_QA_VENV)
	$(FONT_QA_VENV)/bin/pip install -Ur requirements-qa.txt
	touch $@

qa: build.stamp $(FONT_QA_VENV)/touchfile
	for f in $(GF_FONTS); do $(FONT_QA_VENV)/bin/fontbakery check-googlefonts $$f && $(FONT_QA_VENV)/bin/fontbakery check-universal $$f || exit 1; done
	for f in $(UNIVERSAL_FONTS); do $(FONT_QA_VENV)/bin/fontbakery check-universal $$f || exit 1; done

proof: build.stamp
	which diff3proof || (echo "diff3proof not found. Please install it with 'cargo binstall diffenator3'." && exit 1)
	mkdir -p out/ out/proof; for f in fonts/ttf/*.ttf; do diff3proof $$f --output out/proof/$$(basename $$f .ttf); done

images: build.stamp
	$(FONT_VENV)/bin/python3 sources/tools/readme_images.py

update: $(FONT_VENV)/touchfile
	$(FONT_VENV)/bin/pip install --upgrade pip-tools
	# See https://pip-tools.readthedocs.io/en/latest/#a-note-on-resolvers for
	# the `--resolver` flag below.
	$(FONT_VENV)/bin/pip-compile --upgrade --verbose --resolver=backtracking requirements.in
	$(FONT_VENV)/bin/pip-sync requirements.txt

	git commit -m "Update requirements" requirements.txt
	git push

.PHONY: build test qa proof images update sync-check

# The repo boilerplate (workflows, requirements, Makefile) must match the pinned
# font-tools; `font-tools sync` rewrites it.
sync-check: $(FONT_VENV)/touchfile
	$(FONT_VENV)/bin/font-tools sync --check
