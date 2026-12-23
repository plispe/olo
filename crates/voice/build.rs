use std::{env, path::PathBuf};

fn main() {
    println!("cargo:rerun-if-env-changed=OLO_VOICE_MODELS");
    println!("cargo:rerun-if-changed=build.rs");
    let models = env::var_os("OLO_VOICE_MODELS").map(PathBuf::from).unwrap_or_else(|| PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../vendor/deep_filter/models"));
    println!("cargo:rustc-env=OLO_VOICE_MODELS={}", models.display());
}
