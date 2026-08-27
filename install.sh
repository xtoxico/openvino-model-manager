#!/usr/bin/env bash
set -e

echo "=========================================================="
echo "  Instalador de OVM - OpenVINO Model Manager"
echo "=========================================================="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${HOME}/.local/share/ovm/venv"
BIN_DIR="${HOME}/.local/bin"

mkdir -p "${BIN_DIR}" "${HOME}/.local/share/ovm"

# Check Python or UV
if command -v uv >/dev/null 2>&1; then
    echo "-> Utilizando 'uv' para configurar el entorno rápido..."
    uv venv "${VENV_DIR}" --python python3
    uv pip install -r "${SCRIPT_DIR}/requirements.txt" --python "${VENV_DIR}/bin/python"
    uv pip install -e "${SCRIPT_DIR}" --python "${VENV_DIR}/bin/python"
else
    echo "-> Utilizando python3 venv..."
    python3 -m venv "${VENV_DIR}"
    "${VENV_DIR}/bin/pip" install --upgrade pip
    "${VENV_DIR}/bin/pip" install -r "${SCRIPT_DIR}/requirements.txt"
    "${VENV_DIR}/bin/pip" install -e "${SCRIPT_DIR}"
fi

# Create launcher wrappers in ~/.local/bin
cat << LAUNCHER > "${BIN_DIR}/ovm"
#!/usr/bin/env bash
exec "${VENV_DIR}/bin/python" -m ovm.cli "\$@"
LAUNCHER
chmod +x "${BIN_DIR}/ovm"

cat << LAUNCHER_SRV > "${BIN_DIR}/ovm-server"
#!/usr/bin/env bash
exec "${VENV_DIR}/bin/python" -m ovm.server "\$@"
LAUNCHER_SRV
chmod +x "${BIN_DIR}/ovm-server"

# Install systemd service
SERVICE_DIR="${HOME}/.config/systemd/user"
mkdir -p "${SERVICE_DIR}"
cp "${SCRIPT_DIR}/systemd/openvino-server.service" "${SERVICE_DIR}/openvino-server.service"
systemctl --user daemon-reload

echo ""
echo "=========================================================="
echo " ¡Instalación de OVM completada con éxito!"
echo " Puedes ejecutar:"
echo "   ovm          -> Abre el menú interactivo"
echo "   ovm list     -> Lista los modelos instalados"
echo "   ovm search   -> Muestra el catálogo de modelos"
echo "   ovm chat     -> Inicia un chat en terminal"
echo "=========================================================="
