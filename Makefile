# Automata Mono build. Works with the GNU Make 3.81 that ships with macOS.

SHELL := /bin/bash
.DEFAULT_GOAL := all
.DELETE_ON_ERROR:

FONTFORGE ?= fontforge
TTFAUTOHINT ?= ttfautohint
WOFF2_COMPRESS ?= woff2_compress
PNGQUANT ?= pngquant
UV ?= uv

# Pinned upstream revisions. Existing checkouts must match; see `make sources`.
ROBOTO_DIR := RobotoMono
ROBOTO_URL := https://github.com/googlefonts/RobotoMono.git
ROBOTO_REV := 7bf0b33178844cc7d0c9915b746ece1be7f46bea
# JetBrains Mono v2.304, which supplies ligatures, box drawing, and block elements.
JETBRAINS_DIR := JetBrainsMono
JETBRAINS_URL := https://github.com/JetBrains/JetBrainsMono.git
JETBRAINS_REV := cd5227bd1f61dff3bbd6c814ceaf7ffd95e947d9

BUILD_DIR := build
OUTPUT_DIR := fonts
WEBFONTS_DIR := docs/assets/fonts
SPECIMENS_DIR := docs/assets/images

# Keep in sync with STYLES and JETBRAINS_WEIGHTS in scripts/config.py. Box
# drawing comes from Regular; ligatures from the weights JETBRAINS_WEIGHTS maps to.
STYLES := Thin ThinItalic Light LightItalic Regular Italic Medium MediumItalic Bold BoldItalic
JETBRAINS_WEIGHTS := Thin ExtraLight Regular SemiBold Bold

UPSTREAM_FONTS := $(STYLES:%=$(ROBOTO_DIR)/fonts/ttf/RobotoMono-%.ttf)
JETBRAINS_FONTS := $(JETBRAINS_WEIGHTS:%=$(JETBRAINS_DIR)/fonts/ttf/JetBrainsMono-%.ttf)
BUILD_SCRIPTS := scripts/build_font.py scripts/config.py scripts/ligatures.py scripts/box_drawing.py \
	$(wildcard scripts/customizations/*.py)
FINAL_FONTS := $(STYLES:%=$(OUTPUT_DIR)/AutomataMono-%.ttf)
FONTFORGE_FONTS := $(STYLES:%=$(BUILD_DIR)/AutomataMono-%.fontforge.ttf)
MANIFESTS := $(STYLES:%=$(BUILD_DIR)/AutomataMono-%.json)
LICENSES := $(OUTPUT_DIR)/OFL-Roboto-Mono.txt $(OUTPUT_DIR)/OFL-JetBrains-Mono.txt

# Known FontForge noise: upstream glyph name quirks and the ligatures' ignore
# rules, which apply no lookups by design.
FONTFORGE_NOISE := sed -E \
	-e "/^Core python package 'pkg_resources' not found: Cannot discover plugins$$/d" \
	-e '/^This contextual rule applies no lookups\.$$/d' \
	-e '/^The glyph named [A-Za-z]+ is mapped to U\+[0-9A-F]+\.$$/d' \
	-e '/^But its name indicates it should be mapped to U\+[0-9A-F]+\.$$/d'

.PHONY: all build check proof specimens webfonts docs sources verify-sources deps clean

all: check

build: $(FINAL_FONTS) $(LICENSES)

check: build $(MANIFESTS)
	$(UV) run --locked python scripts/validate.py --roboto-dir "$(ROBOTO_DIR)" \
		--build-dir "$(BUILD_DIR)" --output-dir "$(OUTPUT_DIR)"

proof: build
	$(UV) run --locked python scripts/proof.py --roboto-dir "$(ROBOTO_DIR)" \
		--fonts-dir "$(OUTPUT_DIR)" --output-dir "$(BUILD_DIR)/proof"

specimens: sources
	@command -v "$(PNGQUANT)" >/dev/null || { echo "Install pngquant: brew install pngquant" >&2; exit 1; }
	$(UV) run --locked python scripts/specimen.py --roboto-dir "$(ROBOTO_DIR)" \
		--fonts-dir "$(OUTPUT_DIR)" --output-dir "$(SPECIMENS_DIR)"
	$(PNGQUANT) --force --strip --speed 1 --ext .png -- \
		"$(SPECIMENS_DIR)/specimen-1.png" "$(SPECIMENS_DIR)/specimen-2.png"

webfonts:
	@command -v "$(WOFF2_COMPRESS)" >/dev/null || { echo "Install woff2: brew install woff2" >&2; exit 1; }
	mkdir -p "$(WEBFONTS_DIR)"
	tmp=$$(mktemp -d) && trap 'rm -rf "$$tmp"' EXIT && \
	for style in $(STYLES); do \
		cp "$(OUTPUT_DIR)/AutomataMono-$$style.ttf" "$$tmp/AutomataMono-$$style.ttf" && \
		$(WOFF2_COMPRESS) "$$tmp/AutomataMono-$$style.ttf" && \
		mv "$$tmp/AutomataMono-$$style.woff2" "$(WEBFONTS_DIR)/AutomataMono-$$style.woff2" || exit 1; \
	done

docs: webfonts
	$(UV) run --locked zensical build --clean --strict

deps:
	@command -v "$(FONTFORGE)" >/dev/null || { echo "Install FontForge: brew install fontforge" >&2; exit 1; }
	@command -v "$(TTFAUTOHINT)" >/dev/null || { echo "Install ttfautohint: brew install ttfautohint" >&2; exit 1; }
	@command -v "$(UV)" >/dev/null || { echo "Install uv: https://docs.astral.sh/uv/" >&2; exit 1; }

# Fetch exactly one commit into a temporary directory, then move it into place.
define fetch
rm -rf "$(1).tmp"
git init -q "$(1).tmp"
git -C "$(1).tmp" fetch -q --depth 1 "$(2)" "$(3)"
git -C "$(1).tmp" checkout -q --detach FETCH_HEAD
endef

$(ROBOTO_DIR)/.git:
	$(call fetch,$(ROBOTO_DIR),$(ROBOTO_URL),$(ROBOTO_REV))
	mv "$(ROBOTO_DIR).tmp" "$(ROBOTO_DIR)"

$(JETBRAINS_DIR)/.git:
	$(call fetch,$(JETBRAINS_DIR),$(JETBRAINS_URL),$(JETBRAINS_REV))
	mv "$(JETBRAINS_DIR).tmp" "$(JETBRAINS_DIR)"

sources: verify-sources

verify = test "$$(git -C "$(1)" rev-parse HEAD)" = "$(2)" || { \
	echo "$(1) is not at the pinned revision $(2)." >&2; \
	echo "Remove $(1) to fetch it again, or update the pin in the Makefile." >&2; exit 1; }

verify-sources: | $(ROBOTO_DIR)/.git $(JETBRAINS_DIR)/.git
	@$(call verify,$(ROBOTO_DIR),$(ROBOTO_REV))
	@$(call verify,$(JETBRAINS_DIR),$(JETBRAINS_REV))

$(UPSTREAM_FONTS) $(ROBOTO_DIR)/OFL.txt: | $(ROBOTO_DIR)/.git
	@test -f "$@"

$(JETBRAINS_FONTS) $(JETBRAINS_DIR)/OFL.txt: | $(JETBRAINS_DIR)/.git
	@test -f "$@"

$(OUTPUT_DIR):
	mkdir -p "$@"

# Keep intermediate FontForge outputs in build/ for inspection. Listing them
# explicitly avoids .SECONDARY, which loops infinitely in GNU Make 3.81 under
# -j when an existing target depends on a missing secondary prerequisite whose
# own prerequisite is still running.
$(FONTFORGE_FONTS) $(MANIFESTS):

# 1. FontForge: glyph customizations, ligatures, and box drawing, plus a
# manifest of changes.
$(BUILD_DIR)/AutomataMono-%.fontforge.ttf $(BUILD_DIR)/AutomataMono-%.json: \
		$(ROBOTO_DIR)/fonts/ttf/RobotoMono-%.ttf $(JETBRAINS_FONTS) $(BUILD_SCRIPTS) | verify-sources deps
	set -o pipefail; $(FONTFORGE) -quiet -skippyfile -skippyplug -lang=py -script scripts/build_font.py \
		--style "$*" --roboto-dir "$(ROBOTO_DIR)" --jetbrains-dir "$(JETBRAINS_DIR)" \
		--output "$(BUILD_DIR)/AutomataMono-$*.fontforge.ttf" --manifest "$(BUILD_DIR)/AutomataMono-$*.json" \
		2>&1 | $(FONTFORGE_NOISE)

# 2. fontTools: names and metadata. 3. ttfautohint: hinting.
$(OUTPUT_DIR)/AutomataMono-%.ttf: $(BUILD_DIR)/AutomataMono-%.fontforge.ttf $(BUILD_DIR)/AutomataMono-%.json \
		scripts/finalize.py scripts/config.py pyproject.toml uv.lock | deps $(OUTPUT_DIR)
	$(UV) run --locked python scripts/finalize.py --manifest "$(BUILD_DIR)/AutomataMono-$*.json" \
		--input "$<" --output "$(BUILD_DIR)/AutomataMono-$*.unhinted.ttf"
	$(TTFAUTOHINT) "$(BUILD_DIR)/AutomataMono-$*.unhinted.ttf" "$@"

$(OUTPUT_DIR)/OFL-Roboto-Mono.txt: $(ROBOTO_DIR)/OFL.txt | $(OUTPUT_DIR)
	cp "$<" "$@"

$(OUTPUT_DIR)/OFL-JetBrains-Mono.txt: $(JETBRAINS_DIR)/OFL.txt | $(OUTPUT_DIR)
	cp "$<" "$@"

clean:
	rm -rf "$(BUILD_DIR)"
	rm -f $(FINAL_FONTS) $(LICENSES)
