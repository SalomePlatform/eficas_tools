.PHONY: all print-vars pyside2 pyqt5 pyside6 pyqt6 scan clean

# ------------------------------------------------------------------
# Environment
# EnvPath DOIT pointer vers le dossier contenant les venvs
# Exemple :
#   export EnvPath=/home/<myenv>/venvs
# ------------------------------------------------------------------
ifndef EnvPath
$(error EnvPath is not set. Please export EnvPath=/path/to/venvs)
endif
ifndef PROJECT_ROOT
$(error PROJECT_ROOT is not set. Please export PROJECT_ROOT=/path/to/AnyQtBinding)
endif
PYTHON ?= python

PY_PYSIDE2_Candidat := $(EnvPath)/PySide2/bin/python
PY_PYQT5_Candidat   := $(EnvPath)/PyQt5/bin/python
PY_PYSIDE6_Candidat := $(EnvPath)/PySide6/bin/python
PY_PYQT6_Candidat   := $(EnvPath)/PyQt6/bin/python

PY_PYSIDE2 := $(if $(wildcard $(PY_PYSIDE2_Candidat)),$(PY_PYSIDE2_Candidat),$(PYTHON))
PY_PYQT5   := $(if $(wildcard $(PY_PYQT5_Candidat)),$(PY_PYQT5_Candidat),$(PYTHON))
PY_PYSIDE6 := $(if $(wildcard $(PY_PYSIDE6_Candidat)),$(PY_PYSIDE6_Candidat),$(PYTHON))
PY_PYQT6   := $(if $(wildcard $(PY_PYQT6_Candidat)),$(PY_PYQT6_Candidat),$(PYTHON))

# pytest arguments
PYTEST_ARGS := -q --maxfail=1 --ignore=test_efiAnyQtScan.py

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

define run_pytest_checked
	@echo "    → Collecting tests…"
	@OUTPUT=`PYTHONPATH=$(PROJECT_ROOT) \
	EFICAS_QT_API=$(1) $(2) -m pytest --collect-only 2>&1`; \
	STATUS=$$?; \
	if [ $$STATUS -ne 0 ]; then \
		echo "❌ pytest failed during collection for $(1):"; \
		echo "$$OUTPUT"; \
 		exit $$STATUS; \
 	fi; \
	COUNT=`echo "$$OUTPUT" | grep -E "collected [0-9]+ item" \
	| sed -E 's/.*collected ([0-9]+) item.*/\1/'`; \
	if [ -z "$$COUNT" ] || [ "$$COUNT" -eq 0 ]; then \
		echo "❌ ERROR: 0 test collected for $(1)"; \
		exit 1; \
	fi; \
	echo "    → $$COUNT tests collected"; \
	echo "    → Running tests…"; \
	PYTHONPATH=$(PROJECT_ROOT) \
 	EFICAS_QT_API=$(1) $(2) -m pytest $(PYTEST_ARGS)
endef


# ------------------------------------------------------------------
# Global
# ------------------------------------------------------------------

all: print-vars pyside2 pyqt5 pyside6 pyqt6
	@echo "✅ All Qt bindings passed successfully."

print-vars:
	@echo "PY_PYSIDE2_Candidat = $(PY_PYSIDE2_Candidat)"
	@echo "PY_PYQT5_Candidat   = $(PY_PYQT5_Candidat)"
	@echo "PY_PYSIDE6_Candidat = $(PY_PYSIDE6_Candidat)"
	@echo "PY_PYQT6_Candidat   = $(PY_PYQT6_Candidat)"
	@echo "PY_PYSIDE2 = $(PY_PYSIDE2)"
	@echo "PY_PYQT5   = $(PY_PYQT5)"
	@echo "PY_PYSIDE6 = $(PY_PYSIDE6)"
	@echo "PY_PYQT6   = $(PY_PYQT6)"
	@echo "PYTEST_ARGS = $(PYTEST_ARGS)"

# ------------------------------------------------------------------
# Qt bindings
# ------------------------------------------------------------------

pyside2:
	@echo "▶ Testing PySide2 (Qt5)"
	$(call run_pytest_checked,PySide2,$(PY_PYSIDE2))

pyqt5:
	@echo "▶ Testing PyQt5 (Qt5)"
	$(call run_pytest_checked,pyqt5,$(PY_PYQT5))

pyside6:
	@echo "▶ Testing PySide6 (Qt6)"
	$(call run_pytest_checked,PySide6,$(PY_PYSIDE6))

pyqt6:
	@echo "▶ Testing PyQt6 (Qt6)"
	$(call run_pytest_checked,pyqt6,$(PY_PYQT6))

# ------------------------------------------------------------------
# Misc
# ------------------------------------------------------------------

scan:
	@echo "▶ Testing efiAnyQtScan (system python)"
	@$(PYTHON) -m pytest -q --maxfail=1 test_efiAnyQtScan.py

clean:
	rm -rf  __pycache__ .pytest_cache
