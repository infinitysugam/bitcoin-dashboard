# Create a .nvmrc with your target Node version
echo "18" > .nvmrc

# Load nvm and use that version
export NVM_DIR="$([ -z "${XDG_CONFIG_HOME-}" ] && printf %s "${HOME}/.nvm" || printf %s "${XDG_CONFIG_HOME}/nvm")"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm install       # reads .nvmrc
nvm use

