#!/usr/bin/env bash
set -uo pipefail
# NOTE:
# - pas de "set -e" : on veut continuer même si un env échoue
# - on gère les erreurs explicitement pour pouvoir construire les autres venv

###############################################################################
# setup_qt_python_envs_clean.sh
#
# - Création de venv Python pour : PySide2 / PyQt5 / PySide6 / PyQt6
# - Continue même si un environnement échoue
# - Ne dépend pas d'un packaging système (apt/dpkg/...)
# - N'utilise PAS "activate/deactivate" ; appelle directement le python du venv
# - Vérifie le runtime Qt réel (plugins + ldd + QApplication)
###############################################################################

: "${EnvPath:?EnvPath non défini}"
mkdir -p "$EnvPath"

REBUILD="${REBUILD:-auto}"   # auto | force | skip
LOG_PREFIX="[QT-ENV]"
STATUS_DIR="$EnvPath/.status"
mkdir -p "$STATUS_DIR"

###############################################################################
# Logs
###############################################################################

log() {
    echo "${LOG_PREFIX} $*"
}

warn() {
    echo "${LOG_PREFIX} [WARN] $*" >&2
}

err() {
    echo "${LOG_PREFIX} [ERROR] $*" >&2
}

status_file() {
    local name="$1"
    echo "$STATUS_DIR/${name}.status"
}

write_status() {
    local name="$1"
    local status="$2"
    local message="$3"
    {
        echo "status=$status"
        echo "message=$message"
        echo "date=$(date -Is)"
    } > "$(status_file "$name")"
}

###############################################################################
# Python helpers
###############################################################################

python_version() {
    python3 - <<'PY'
import sys
print(".".join(map(str, sys.version_info[:3])))
PY
}

version_in_range() {
    python3 - "$1" "$2" "$3" <<'PY'
import sys

def parse(v):
    parts = [int(x) for x in v.split('.')]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])

v = parse(sys.argv[1])
vmin = parse(sys.argv[2])
vmax = parse(sys.argv[3])
sys.exit(0 if (vmin <= v <= vmax) else 1)
PY
}

venv_python() {
    local env_path="$1"
    echo "$env_path/bin/python"
}

###############################################################################
# Installation Python dans un venv (sans activate/deactivate)
###############################################################################

install_pkg_in_env() {
    local env_path="$1"
    local pkg="$2"
    local py
    py="$(venv_python "$env_path")"

    if [[ "$pkg" == "PySide6" ]]; then
        log "Installation $pkg avec --no-compile"
        LANG=C.UTF-8 LC_ALL=C.UTF-8 "$py" -m pip install --no-compile "$pkg"
    elif [[ "$pkg" == "PyQt6" ]]; then
        log "Installation $pkg (wheel obligatoire)"
        LANG=C.UTF-8 LC_ALL=C.UTF-8 "$py" -m pip install --only-binary=:all: "$pkg"
    else
        log "Installation $pkg"
        LANG=C.UTF-8 LC_ALL=C.UTF-8 "$py" -m pip install "$pkg"
    fi
}

install_if_missing_in_env() {
    local env_path="$1"
    local pkg="$2"
    local module="${3:-$2}"
    local py
    py="$(venv_python "$env_path")"

    if ! "$py" - <<PY
import importlib
import sys
try:
    importlib.import_module("$module")
except Exception:
    sys.exit(1)
PY
    then
        log "Installation de $pkg dans $(basename "$env_path")"
        "$py" -m pip install --only-binary=:all: "$pkg"
    fi
}

setup_tools() {
    local env_path="$1"
    install_if_missing_in_env "$env_path" pytest pytest
}

###############################################################################
# Validation de base d'un env existant
###############################################################################

is_env_valid() {
    local path="$1"
    local check_cmd="$2"
    local py="$path/bin/python"

    [[ -x "$py" ]] || return 1
    [[ -f "$path/.completed" ]] || return 1

    "$py" -c "$check_cmd" >/dev/null 2>&1 || return 1
    return 0
}

###############################################################################
# Détection Qt dans un venv
###############################################################################

qt_binding_info() {
    local env_path="$1"
    local py
    py="$(venv_python "$env_path")"

    "$py" - <<'PY'
import sys

candidates = [
    ("PyQt6",   "PyQt6.QtCore"),
    ("PySide6", "PySide6.QtCore"),
    ("PyQt5",   "PyQt5.QtCore"),
    ("PySide2", "PySide2.QtCore"),
]

binding = None
qt_version = None
plugin_path = None

for name, modname in candidates:
    try:
        mod = __import__(modname, fromlist=["dummy"])
        binding = name
        if name.startswith("PyQt"):
            qt_version = getattr(mod, "QT_VERSION_STR", None)
        else:
            qt_version = mod.qVersion()

        QLibraryInfo = getattr(mod, "QLibraryInfo")
        try:
            plugin_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.PluginsPath)  # Qt6
        except Exception:
            plugin_path = QLibraryInfo.location(QLibraryInfo.PluginsPath)          # Qt5
        break
    except Exception:
        pass

print(f"binding={binding}")
print(f"qt_version={qt_version}")
print(f"plugin_path={plugin_path}")
PY
}

qt_plugin_path() {
    local env_path="$1"
    local py
    py="$(venv_python "$env_path")"

    "$py" - <<'PY'
candidates = [
    ("PyQt6",   "PyQt6.QtCore"),
    ("PySide6", "PySide6.QtCore"),
    ("PyQt5",   "PyQt5.QtCore"),
    ("PySide2", "PySide2.QtCore"),
]

for name, modname in candidates:
    try:
        mod = __import__(modname, fromlist=["dummy"])
        QLibraryInfo = getattr(mod, "QLibraryInfo")
        try:
            print(QLibraryInfo.path(QLibraryInfo.LibraryPath.PluginsPath))
        except Exception:
            print(QLibraryInfo.location(QLibraryInfo.PluginsPath))
        break
    except Exception:
        pass
PY
}

###############################################################################
# Audit runtime Qt (sans packaging système)
###############################################################################

qt_runtime_audit() {
    local env_path="$1"
    local report_file="$2"

    local py
    py="$(venv_python "$env_path")"

    {
        echo "===== QT RUNTIME AUDIT ====="
        date -Is
        echo "env_path=$env_path"
        echo "python=$py"
        "$py" -V
        echo "DISPLAY=${DISPLAY-<unset>}"
        echo "WAYLAND_DISPLAY=${WAYLAND_DISPLAY-<unset>}"
        echo "XDG_SESSION_TYPE=${XDG_SESSION_TYPE-<unset>}"
        echo "QT_QPA_PLATFORM=${QT_QPA_PLATFORM-<unset>}"
        echo
        qt_binding_info "$env_path"
        echo
    } > "$report_file" 2>&1

    local plugin_dir
    plugin_dir="$(qt_plugin_path "$env_path")"

    if [[ -z "$plugin_dir" || ! -d "$plugin_dir" ]]; then
        echo "ERREUR: répertoire de plugins Qt introuvable" >> "$report_file"
        return 1
    fi

    {
        echo "plugins_dir=$plugin_dir"
        echo
        echo "===== platforms/ ====="
        if [[ -d "$plugin_dir/platforms" ]]; then
            ls -1 "$plugin_dir/platforms"
        else
            echo "ERREUR: sous-répertoire 'platforms' absent"
        fi
    } >> "$report_file" 2>&1

    local fail=0
    local found_any=0
    local f

    for f in "$plugin_dir"/platforms/libqxcb.so "$plugin_dir"/platforms/libqwayland*.so; do
        [[ -f "$f" ]] || continue
        found_any=1
        {
            echo
            echo "===== ldd $f ====="
            ldd "$f" || true
        } >> "$report_file" 2>&1

        if ldd "$f" 2>/dev/null | grep -q "not found"; then
            fail=1
        fi
    done

    if [[ $found_any -eq 0 ]]; then
        echo "ERREUR: aucun plugin de plateforme Qt exploitable trouvé" >> "$report_file"
        return 1
    fi

    return "$fail"
}

###############################################################################
# Smoke test QApplication
# codes retour:
#   0 = OK
#   1 = échec QApplication
#   2 = skip (pas de DISPLAY/WAYLAND_DISPLAY)
###############################################################################

qt_gui_smoke_test() {
    local env_path="$1"
    local report_file="$2"

    local py
    py="$(venv_python "$env_path")"

    "$py" - <<'PY' >> "$report_file" 2>&1
import os
import sys

print()
print("===== QT GUI SMOKE TEST =====")

if not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
    print("SKIP: aucun DISPLAY / WAYLAND_DISPLAY défini")
    raise SystemExit(2)

def try_binding(binding):
    if binding == "PyQt6":
        from PyQt6.QtWidgets import QApplication, QWidget
        app = QApplication.instance() or QApplication([])
        w = QWidget()
        w.setWindowTitle("smoke")
        w.close()
        return "PyQt6"

    if binding == "PySide6":
        from PySide6.QtWidgets import QApplication, QWidget
        app = QApplication.instance() or QApplication([])
        w = QWidget()
        w.setWindowTitle("smoke")
        w.close()
        return "PySide6"

    if binding == "PyQt5":
        from PyQt5.QtWidgets import QApplication, QWidget
        app = QApplication.instance() or QApplication([])
        w = QWidget()
        w.setWindowTitle("smoke")
        w.close()
        return "PyQt5"

    if binding == "PySide2":
        from PySide2.QtWidgets import QApplication, QWidget
        app = QApplication.instance() or QApplication([])
        w = QWidget()
        w.setWindowTitle("smoke")
        w.close()
        return "PySide2"

for candidate in ("PyQt6", "PySide6", "PyQt5", "PySide2"):
    try:
        used = try_binding(candidate)
        print(f"QApplication OK via {used}")
        raise SystemExit(0)
    except ImportError:
        continue

print("Aucun binding Qt utilisable trouvé")
raise SystemExit(1)
PY

    return $?
}

###############################################################################
# Construction / reconstruction d'un env
###############################################################################

build_env() {
    local name="$1"
    local pkg="$2"
    local min_py="$3"
    local max_py="$4"
    local check_cmd="$5"

    local env_path="$EnvPath/$name"
    local pyv
    pyv="$(python_version)"

    log "=== $name (Python $pyv requis: [$min_py - $max_py]) ==="

    if ! version_in_range "$pyv" "$min_py" "$max_py"; then
        warn "$name ignoré : Python $pyv incompatible"
        write_status "$name" "skipped" "python_incompatible:$pyv"
        echo
        return 0
    fi

    if [[ -d "$env_path" ]]; then
        case "$REBUILD" in
            force)
                log "$name : reconstruction forcée"
                rm -rf "$env_path"
                ;;
            skip)
                log "$name : répertoire existant conservé (REBUILD=skip)"
                write_status "$name" "skipped" "existing_env_kept"
                echo
                return 0
                ;;
            auto)
                if is_env_valid "$env_path" "$check_cmd"; then
                    log "$name : env déjà valide"
                    write_status "$name" "ok" "already_valid"
                    echo
                    return 0
                else
                    warn "$name : env existant incohérent -> reconstruction"
                    rm -rf "$env_path"
                fi
                ;;
            *)
                warn "REBUILD invalide: $REBUILD (utiliser auto|force|skip)"
                ;;
        esac
    fi

    local report_file="$env_path.qt-report.txt"
    local py

    if ! python3 -m venv "$env_path"; then
        err "$name : échec création venv"
        write_status "$name" "failed" "venv_creation_failed"
        echo
        return 1
    fi

    py="$(venv_python "$env_path")"

    if ! "$py" -m ensurepip --upgrade; then
        err "$name : ensurepip a échoué"
        write_status "$name" "failed" "ensurepip_failed"
        echo
        return 1
    fi

    if ! "$py" -m pip install --upgrade pip setuptools wheel; then
        err "$name : upgrade pip/setuptools/wheel a échoué"
        write_status "$name" "failed" "bootstrap_pip_failed"
        echo
        return 1
    fi

    if ! install_pkg_in_env "$env_path" "$pkg"; then
        err "$name : installation de $pkg a échoué"
        write_status "$name" "failed" "qt_binding_install_failed"
        echo
        return 1
    fi

    log "$name : vérification import/version"
    if ! "$py" -c "$check_cmd"; then
        err "$name : check_cmd a échoué"
        write_status "$name" "failed" "check_cmd_failed"
        echo
        return 1
    fi

    if ! setup_tools "$env_path"; then
        err "$name : installation outils (pytest) a échoué"
        write_status "$name" "failed" "setup_tools_failed"
        echo
        return 1
    fi

    # Audit runtime natif (plugins Qt + ldd)
    if ! qt_runtime_audit "$env_path" "$report_file"; then
        warn "$name : audit runtime Qt en échec (voir $report_file)"
        touch "$env_path/.completed"
        write_status "$name" "warning" "runtime_audit_failed"
        echo
        return 0
    fi

    qt_gui_smoke_test "$env_path" "$report_file"
    local smoke_rc=$?

    case "$smoke_rc" in
        0)
            touch "$env_path/.completed"
            touch "$env_path/.qt_ready"
            log "$name : QApplication OK"
            write_status "$name" "ok" "qt_gui_ready"
            ;;
        2)
            touch "$env_path/.completed"
            warn "$name : env construit, mais smoke test GUI non exécuté (pas de display)"
            write_status "$name" "warning" "no_display_for_smoke_test"
            ;;
        *)
            touch "$env_path/.completed"
            warn "$name : env construit, mais QApplication KO (voir $report_file)"
            write_status "$name" "warning" "qapplication_failed"
            ;;
    esac

    echo
    return 0
}

###############################################################################
# Résumé final
###############################################################################

print_summary() {
    echo
    log "===== Résumé ====="

    local sf
    shopt -s nullglob
    for sf in "$STATUS_DIR"/*.status; do
        local name
        name="$(basename "$sf" .status)"
        local status message
        status="$(grep '^status=' "$sf" | head -n1 | cut -d= -f2-)"
        message="$(grep '^message=' "$sf" | head -n1 | cut -d= -f2-)"
        echo " - $name : $status ($message)"
    done
    shopt -u nullglob
}

###############################################################################
# Exécution
###############################################################################

build_env "PySide2" "PySide2" "3.5" "3.10" 'import PySide2; from PySide2 import QtCore; print(QtCore.qVersion())'

build_env "PyQt5" "PyQt5" "3.5" "3.11" 'from PyQt5 import QtCore; print(QtCore.QT_VERSION_STR)'

build_env "PySide6" "PySide6" "3.6" "3.13" 'import PySide6; from PySide6 import QtCore; print(QtCore.qVersion())'

build_env "PyQt6" "PyQt6" "3.7" "3.13" 'from PyQt6 import QtCore; print(QtCore.QT_VERSION_STR)'

print_summary
log "=== Terminé ==="
