%global debug_package %{nil}

Name:           dnsproxy
Version:        0.87.1
Release:        1%{?dist}
Summary:        Simple DNS proxy with DoH, DoT, DoQ and DNSCrypt support
License:        Apache-2.0
URL:            https://github.com/AdguardTeam/dnsproxy
Packager:       Salman Shafi <hello@salmanshafi.net>

Source0:        https://github.com/AdguardTeam/dnsproxy/releases/download/v%{version}/dnsproxy-linux-amd64-v%{version}.tar.gz
Source1:        https://github.com/AdguardTeam/dnsproxy/releases/download/v%{version}/dnsproxy-linux-arm64-v%{version}.tar.gz
Source10:       https://raw.githubusercontent.com/AdguardTeam/dnsproxy/v%{version}/config.yaml.dist
Source90:       https://raw.githubusercontent.com/AdguardTeam/dnsproxy/v%{version}/LICENSE

BuildRequires:  systemd-rpm-macros
%{?systemd_requires}
%{?sysusers_requires}

%description
dnsproxy is a simple DNS proxy server supporting DNS-over-HTTPS, DNS-over-TLS,
DNS-over-QUIC and DNSCrypt, with caching, DNSSEC validation, and parallel,
load-balanced or fastest-address upstream modes.

%prep
%setup -q -c -T
%ifarch x86_64
tar -xzf %{SOURCE0}
mv linux-amd64/dnsproxy .
%endif
%ifarch aarch64
tar -xzf %{SOURCE1}
mv linux-arm64/dnsproxy .
%endif
cp %{SOURCE10} config.yaml
cp %{SOURCE90} LICENSE

cat > dnsproxy.sysusers.conf << 'EOF'
u dnsproxy - "dnsproxy DNS proxy" /var/lib/dnsproxy /sbin/nologin
EOF

cat > dnsproxy.service << 'EOF'
[Unit]
Description=dnsproxy DNS resolver
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=dnsproxy
Group=dnsproxy
ExecStart=%{_bindir}/dnsproxy --config-path=%{_sysconfdir}/dnsproxy/config.yaml
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
PrivateDevices=true
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictNamespaces=true
LockPersonality=true
MemoryDenyWriteExecute=true
SystemCallFilter=@system-service
Restart=on-failure
RestartSec=2s
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF

%build

%install
install -D -p -m 0755 dnsproxy %{buildroot}%{_bindir}/dnsproxy
install -D -p -m 0640 config.yaml %{buildroot}%{_sysconfdir}/dnsproxy/config.yaml
install -D -p -m 0644 dnsproxy.service %{buildroot}%{_unitdir}/dnsproxy.service
install -D -p -m 0644 dnsproxy.sysusers.conf %{buildroot}%{_sysusersdir}/dnsproxy.conf

%pre
%sysusers_create_compat %{_sysusersdir}/dnsproxy.conf 2>/dev/null
getent group dnsproxy >/dev/null || groupadd -r dnsproxy
getent passwd dnsproxy >/dev/null || \
    useradd -r -g dnsproxy -d /var/lib/dnsproxy -s /sbin/nologin \
            -c "dnsproxy DNS proxy" dnsproxy
exit 0

%post
%systemd_post dnsproxy.service

%preun
%systemd_preun dnsproxy.service

%postun
%systemd_postun_with_restart dnsproxy.service

%files
%license LICENSE
%{_bindir}/dnsproxy
%{_unitdir}/dnsproxy.service
%{_sysusersdir}/dnsproxy.conf
%attr(0750,root,dnsproxy) %dir %{_sysconfdir}/dnsproxy
%attr(0640,root,dnsproxy) %config(noreplace) %{_sysconfdir}/dnsproxy/config.yaml

%changelog
* Fri Dec 11 2026 Salman Shafi <hello@salmanshafi.net> - 0.87.1-1
- Initial package of dnsproxy 0.87.1 from upstream release binaries
- Ship upstream config.yaml.dist as default configuration
- Add systemd unit that will run dnsproxy on non-root user safely
