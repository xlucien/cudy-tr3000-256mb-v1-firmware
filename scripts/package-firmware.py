import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from datetime import date
from pathlib import Path

variant = sys.argv[1]
target = Path("bin/targets/mediatek/filogic")
device = "cudy_tr3000-256mb-v1"
image, = target.glob(f"*{device}-squashfs-sysupgrade.bin")
vmlinux, = Path("build_dir").glob("target-*/linux-mediatek_filogic/linux-*/vmlinux")

def run(*args):
    return subprocess.check_output(args, text=True)

assert re.search(r"\s\.BTF\s", run("readelf", "-SW", vmlinux))
with tempfile.TemporaryDirectory() as scratch:
    work = Path(scratch)
    metadata = work / "metadata.json"
    run("staging_dir/host/bin/fwtool", "-i", metadata, image)
    names = set(json.loads(metadata.read_text())["supported_devices"])
    assert names == {"cudy,tr3000-256mb-v1", "R103"}, names
    with tarfile.open(image) as archive:
        prefix = f"sysupgrade-{device}/"
        assert f"BOARD={device}".encode() in archive.extractfile(prefix + "CONTROL").read().splitlines()
        kernel = archive.getmember(prefix + "kernel")
        root = archive.getmember(prefix + "root")
        assert kernel.size + root.size < 0xe600000
        for member, name in [(kernel, "kernel.itb"), (root, "root.squashfs")]:
            with archive.extractfile(member) as src, (work / name).open("wb") as dst:
                shutil.copyfileobj(src, dst)
    fit = run("staging_dir/host/bin/mkimage", "-l", work / "kernel.itb")
    assert "lzma compressed" in fit
    db = run("unsquashfs", "-cat", work / "root.squashfs", "lib/apk/db/installed")
    entries = dict(re.findall(r"^P:(.+)\nV:(.+)$", db, re.M))
    kernel_version = entries["kernel"].split("~", 1)[0].split("-", 1)[0]
    assert re.fullmatch(r"6\.12\.\d+", kernel_version), entries["kernel"]
    assert vmlinux.parent.name == f"linux-{kernel_version}", kernel_version
    required = {"kmod-mt_wifi", "kmod-conninfra", "kmod-warp", "luci-app-mtwifi-cfg"}
    if variant in {"MINI", "NOPROXY"}:
        required |= {"kmod-sched-bpf", "kmod-veth", "kmod-nft-queue"}
    apps = "aria2 ddns diskman ksmbd minidlna modemband nfs sms-tool-js sqm ttyd usb-printer vsftpd wol zerotier".split()
    if variant != "MINI":
        required |= {f"luci-app-{name}" for name in apps}
        required |= {"luci-app-store", "luci-lib-taskd", "luci-lib-xterm", "taskd", "luci-theme-argon", "tr3000-toggle"}
        run("unsquashfs", "-cat", work / "root.squashfs", "usr/share/luci/menu.d/luci-app-argon-config.json")
    if variant == "MINI":
        assert "tr3000-toggle" not in entries
    else:
        assert entries["tr3000-toggle"] == "7", entries["tr3000-toggle"]
        config = run("unsquashfs", "-cat", work / "root.squashfs", "etc/config/tr3000-toggle")
        for option in ("global_enabled", "led_enabled", "wifi_enabled", "proxy_enabled", "reset_single_enabled", "reset_double_enabled", "reset_triple_enabled"):
            assert f"option {option} '0'" in config, option
        menu = json.loads(run("unsquashfs", "-cat", work / "root.squashfs", "usr/share/luci/menu.d/tr3000-toggle.json"))
        assert menu["admin/system/tr3000-toggle"]["title"] == "按键控制"
        for path in ("etc/uci-defaults/99-tr3000-toggle", "usr/sbin/tr3000-reset-control", "usr/sbin/tr3000-toggle-proxy", "www/luci-static/resources/view/tr3000-toggle.css"):
            assert run("unsquashfs", "-cat", work / "root.squashfs", path)
    groups = {
        "HONK": {"honk", "luci-app-honk"},
        "PW": {"luci-app-passwall", "luci-i18n-passwall-zh-cn", "sing-box"},
        "OPENCLASH": {"luci-app-openclash", "openclash-meta-core"},
        "DAED": {"daed", "luci-app-daede", "kmod-xdp-sockets-diag"},
    }
    required |= groups.get(variant, set())
    forbidden = set().union(*(v for k, v in groups.items() if k != variant))
    forbidden |= {"kmod-mt_wifi7", "kmod-mt7915e", "luci-app-passwall2", "xray-core", "toggle-switch"}
    assert not (required - entries.keys() or forbidden & entries.keys()), (required - entries.keys(), forbidden & entries.keys())
    manifest = "".join(f"{k} - {v}\n" for k, v in sorted(entries.items()))

stamp = os.environ["TR3000_STAMP"]
dest = Path(os.environ["TR3000_OUTPUT"]) / f"ImmortalWrt-25.12-Cudy TR3000 256MB-{variant}-{stamp}.zip"
entry = f"immortalwrt-25.12-{device}-squashfs-sysupgrade-{stamp}-{variant}"
assert not dest.exists(), dest
sha = hashlib.sha256(image.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(dir=dest.parent) as staging:
    staged = Path(staging) / dest.name
    with zipfile.ZipFile(staged, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as out:
        out.write(image, f"{entry}.bin")
        out.writestr(f"{entry}.manifest", manifest)
    with zipfile.ZipFile(staged) as out:
        assert out.namelist() == [f"{entry}.bin", f"{entry}.manifest"]
        assert out.testzip() is None and hashlib.sha256(out.read(f"{entry}.bin")).hexdigest() == sha
    staged.rename(dest)
(dest.parent / f'kernel-{os.environ["PROFILE"]}.txt').write_text(kernel_version + "\n")
print(f"{dest}\nKernel {kernel.size} bytes; rootfs {root.size} bytes; BIN SHA256 {sha}")
