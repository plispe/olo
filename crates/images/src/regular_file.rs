use std::{fs::File, io, os::fd::AsRawFd, os::unix::fs::OpenOptionsExt, path::Path};

pub(crate) fn open(path: &Path) -> io::Result<File> {
    // Resolve the path before a readable open can reach a device or pipe.
    let pinned = olo_files::file::open_path(path, libc::O_PATH)?;
    if !pinned.metadata()?.is_file() {
        return Err(io::Error::new(io::ErrorKind::InvalidInput, "Expected a regular file."));
    }
    File::options().read(true).custom_flags(libc::O_NONBLOCK).open(format!("/proc/self/fd/{}", pinned.as_raw_fd()))
}
