#!/usr/bin/env bash
# Sourced by setup.sh --check on Chimera. Read the local APK index only.
check_chimera_build() {
    local i check provider packages channel vt
    local missing=0
    local -a needs=()
    for i in "${!NEEDS[@]}"; do
        [[ ${SECTIONS[$i]} == build ]] || continue
        read -r check _ <<< "${NEEDS[$i]}"
        # Only the GNU targets select mold in .cargo/config.toml.
        [[ $check == cmd:mold ]] && continue
        have_it "$check" && continue
        missing=1
        case $check in
            cmd:* | pc:*) provider=$check ;;
            lib:libclang.so) provider=llvm-clang-libs ;;
            *) echo "No APK check for $check"; continue ;;
        esac
        if ! packages=$(apk search --no-network -x "$provider") || [[ -z $packages ]]; then
            echo "No local APK provider for $provider"
        else
            needs+=("$provider")
        fi
    done
    if (( ${#needs[@]} )); then
        printf 'Missing APK dependencies:'
        printf ' %s' "${needs[@]}"
        printf '\n'
    fi
    channel=$(awk -F'"' '/^channel = / {print $2}' rust-toolchain.toml)
    if ! command -v cargo >/dev/null || ! command -v rustup >/dev/null || ! rustup toolchain list | grep -E "^$channel-$(uname -m)-unknown-linux-musl( |$)" >/dev/null; then
        echo "Check the native musl Rust toolchain ($channel) and Cargo."
        missing=1
    fi
    vt=${GHOSTTY_VT_LIB_DIR:-vendor/ghostty-vt/lib/$(uname -m)-linux-musl}/libghostty-vt.a
    if [[ ! -s $vt ]] || [[ $(head -c 7 "$vt") != '!<arch>' ]]; then
        echo "Missing archive $vt. Fetch Git LFS objects from upstream."
        missing=1
    fi
    if (( missing )); then return 1; fi
    echo "Chimera build checks passed. Session dependencies were not checked."
}
