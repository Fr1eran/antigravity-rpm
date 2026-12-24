# ============================================================================
# antigravity-app.spec — Fedora RPM spec for Google Antigravity App
# ============================================================================
# This is an unofficial community package. Antigravity is proprietary
# software developed by Google. This spec file simply repackages the upstream
# pre-built Linux tarball for convenient installation via DNF.
# ============================================================================

%global debug_package   %{nil}
%global __strip         /bin/true
%global _build_id_links none

%global install_dir     /opt/%{name}

Name:           antigravity-app
Version:        2.43.1
Release:        1%{?dist}
Summary:        Google Antigravity App — Agent orchestration platform
License:        LicenseRef-Google-Antigravity
URL:            https://antigravity.google/

# The tarballs are downloaded at build time via the .copr/Makefile
# URL_X64:        https://storage.googleapis.com/antigravity-public/antigravity-hub/2.43.1-4643048328658944/linux-x64/Antigravity.tar.gz
# URL_ARM64:      https://storage.googleapis.com/antigravity-public/antigravity-hub/2.43.1-4643048328658944/linux-arm/Antigravity.tar.gz
Source0:        antigravity-app-x64.tar.gz
Source1:        antigravity-app-arm64.tar.gz

# Desktop and system integration files (shipped in this repo)
Source2:        antigravity-app.desktop
Source3:        antigravity-app-url-handler.desktop
Source4:        antigravity-app.appdata.xml
Source5:        antigravity-app-wrapper.sh
Source6:        antigravity-app.png

Provides:       antigravity = %{version}-%{release}
ExclusiveArch:  x86_64 aarch64

# ---- Build dependencies ----
BuildRequires:  python3

# ---- Disable automatic dependency scanning ----
# The upstream binary bundles its own Electron/Chromium/Node.js runtime.
AutoReqProv:    no

# ---- Runtime dependencies ----
Requires:       alsa-lib
Requires:       at-spi2-core
Requires:       bash
Requires:       cairo
Requires:       cups-libs
Requires:       curl
Requires:       dbus-libs
Requires:       expat
Requires:       glib2
Requires:       glibc
Requires:       gtk3
Requires:       libgcc
Requires:       libX11
Requires:       libXcomposite
Requires:       libXdamage
Requires:       libXext
Requires:       libXfixes
Requires:       libXrandr
Requires:       libxcb
Requires:       libxkbcommon
Requires:       libxkbfile
Requires:       libsecret
Requires:       libsoup3
Requires:       libstdc++
Requires:       mesa-libgbm
Requires:       nspr
Requires:       nss
Requires:       openssl
Requires:       pango
Requires:       systemd-libs
Requires:       webkit2gtk4.1

%description
Google Antigravity App is an agentic AI development platform from Google,
orchestrating intelligent agents across your machine independently of an IDE.

This is an UNOFFICIAL community package for Fedora. It repackages the
upstream prebuilt Linux release under /opt/antigravity-app and provides
a command-line wrapper and desktop entries.

# ============================================================================
%prep
%setup -q -c -T -n %{name}-%{version}

%ifarch x86_64
tar xzf %{SOURCE0} --strip-components=1
%endif

%ifarch aarch64
tar xzf %{SOURCE1} --strip-components=1
%endif

# ============================================================================
%install
mkdir -p %{buildroot}%{install_dir}
cp -a . %{buildroot}%{install_dir}/

# Standardize binary name inside /opt/antigravity-app
if [ -f %{buildroot}%{install_dir}/antigravity ] && \
   [ ! -f %{buildroot}%{install_dir}/Antigravity ]; then
    ln -sf antigravity %{buildroot}%{install_dir}/Antigravity
fi

# Disable bundled Electron auto-updater if product.json is present
PRODUCT_JSON="%{buildroot}%{install_dir}/resources/app/product.json"
if [ -f "$PRODUCT_JSON" ]; then
    python3 - "$PRODUCT_JSON" <<'PYEOF'
import json
import sys

path = sys.argv[1]
with open(path) as f:
    data = json.load(f)
data["updateUrl"] = ""
with open(path, "w") as f:
    json.dump(data, f, indent="\t")
    f.write("\n")
PYEOF
fi

# Install CLI wrapper script and symlinks
mkdir -p %{buildroot}%{_bindir}
install -m 755 %{SOURCE5} %{buildroot}%{_bindir}/antigravity-app
ln -sf antigravity-app %{buildroot}%{_bindir}/antigravity

# Desktop entries
mkdir -p %{buildroot}%{_datadir}/applications
install -m 644 %{SOURCE2} %{buildroot}%{_datadir}/applications/
install -m 644 %{SOURCE3} %{buildroot}%{_datadir}/applications/

# AppStream metadata
mkdir -p %{buildroot}%{_datadir}/metainfo
install -m 644 %{SOURCE4} %{buildroot}%{_datadir}/metainfo/

# Icons (install to standard hicolor theme for KDE/GNOME and legacy pixmaps)
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/256x256/apps
mkdir -p %{buildroot}%{_datadir}/pixmaps
install -m 644 %{SOURCE6} %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/antigravity-app.png
install -m 644 %{SOURCE6} %{buildroot}%{_datadir}/pixmaps/antigravity-app.png

# Ensure chrome-sandbox permissions (SUID)
chmod 4755 %{buildroot}%{install_dir}/chrome-sandbox 2>/dev/null || true

# ============================================================================
%post
/usr/bin/update-desktop-database &> /dev/null || :
/usr/bin/gtk-update-icon-cache %{_datadir}/icons/hicolor &> /dev/null || :

%postun
/usr/bin/update-desktop-database &> /dev/null || :
/usr/bin/gtk-update-icon-cache %{_datadir}/icons/hicolor &> /dev/null || :

# ============================================================================
%files
%{install_dir}/
%{_bindir}/antigravity-app
%{_bindir}/antigravity
%{_datadir}/applications/antigravity-app.desktop
%{_datadir}/applications/antigravity-app-url-handler.desktop
%{_datadir}/metainfo/antigravity-app.appdata.xml
%{_datadir}/icons/hicolor/256x256/apps/antigravity-app.png
%{_datadir}/pixmaps/antigravity-app.png

# ============================================================================
%changelog
* Thu Dec 24 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.43.1-1
- Update to upstream version 2.43.1
* Wed Dec 23 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.43.0-1
- Update to upstream version 2.43.0
* Fri Dec 18 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.42.0-1
- Update to upstream version 2.42.0
* Thu Dec 17 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.41.2-1
- Update to upstream version 2.41.2
- Use transparent-background 256x256 PNG icon extracted from official icon.ico
* Wed Dec 16 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.41.1-1
- Update to upstream version 2.41.1
* Tue Dec 15 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.41.0-1
- Update to upstream version 2.41.0
* Sat Dec 12 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.40.0-1
- Update to upstream version 2.40.0
* Tue Dec 08 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.39.0-1
- Update to upstream version 2.39.0
* Fri Dec 04 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.38.0-1
- Update to upstream version 2.38.0
* Wed Dec 02 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.37.0-1
- Update to upstream version 2.37.0
* Fri Nov 27 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.36.0-1
- Update to upstream version 2.36.0
* Thu Nov 26 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.35.2-1
- Update to upstream version 2.35.2
* Wed Nov 25 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.35.1-1
- Update to upstream version 2.35.1
* Tue Nov 24 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.35.0-1
- Update to upstream version 2.35.0
* Sat Nov 21 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.34.0-1
- Update to upstream version 2.34.0
* Wed Nov 18 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.33.0-1
- Update to upstream version 2.33.0
* Tue Nov 17 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.32.2-1
- Update to upstream version 2.32.2
* Sat Nov 14 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.32.1-1
- Update to upstream version 2.32.1
* Thu Nov 12 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.31.2-1
- Update to upstream version 2.31.2
* Tue Nov 10 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.31.0-1
- Update to upstream version 2.31.0
* Sun Nov 08 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.29.1-1
- Update to upstream version 2.29.1
* Wed Nov 04 2026 Maintainer <antigravity-rpm@users.noreply.github.com> - 2.29.0-2
- Ship official 512x512 PNG icon in hicolor and pixmaps for full desktop compatibility
- Add update-desktop-database and gtk-update-icon-cache scriptlets
- Enable StartupNotify in desktop entry
* Wed Nov 04 2026 Automated Update <antigravity-rpm@users.noreply.github.com> - 2.29.0-1
- Update to upstream version 2.29.0
- Initial community RPM package for Antigravity App
