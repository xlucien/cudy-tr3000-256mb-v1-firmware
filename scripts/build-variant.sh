#!/usr/bin/env bash
set -euo pipefail
project=$(pwd)
export FORCE_UNSAFE_CONFIGURE=1
export TR3000_OUTPUT="$project/output"
export TR3000_STAMP="$STAMP"
mkdir -p "$TR3000_OUTPUT"
git init openwrt
cd openwrt
git remote add upstream https://github.com/chasey-dev/immortalwrt-mt798x-rebase.git
git fetch --depth 1 upstream "$SOURCE"
git checkout --detach FETCH_HEAD
[[ $(git rev-parse HEAD) == "$SOURCE" ]]
git apply --check "$project/compat.patch"
git apply "$project/compat.patch"
cp -a "$project/overlay/package/." package/
if [[ "$VARIANT" != MINI ]]; then
  mkdir -p reference
  tar -xzf "$RUNNER_TEMP/tr3000-prebuilt.tar.gz" -C reference
else
  rm -rf package/custom/istore-prebuilt package/custom/kenzo-prebuilt package/custom/openclash-meta-core package/custom/pw-prebuilt
fi
cp "$project/configs/feeds.conf" feeds.conf
./scripts/feeds update -a
./scripts/feeds install -a
for path in package/feeds/*/{dnsdist,luci-app-weechat,snort3,knot-resolver,openappid}; do
  if [[ -L "$path" ]]; then rm -- "$path"; fi
done
if [[ "$VARIANT" != MINI ]]; then
  for path in package/feeds/istore/{luci-app-store,luci-lib-taskd,luci-lib-xterm,taskd} package/feeds/luci/{luci-app-passwall,luci-app-openclash,luci-app-daed} package/feeds/packages/{daed,ruby,yaml,unzip,sing-box,chinadns-ng,dns2socks,ipt2socks,tcping,microsocks,lyaml,libyaml}; do
    if [[ -L "$path" ]]; then rm -- "$path"; fi
  done
fi
cp "$project/configs/$FIRMWARE_PROFILE.config" .config
sed -i '/^CONFIG_PACKAGE_tr3000-toggle=/d; /^# CONFIG_PACKAGE_tr3000-toggle is not set$/d' .config
if [[ "$VARIANT" == MINI ]]; then
  echo '# CONFIG_PACKAGE_tr3000-toggle is not set' >> .config
else
  echo 'CONFIG_PACKAGE_tr3000-toggle=y' >> .config
fi
make defconfig
grep -Fx CONFIG_KERNEL_DEBUG_INFO_BTF=y .config
grep -Fx -e CONFIG_TARGET_DEVICE_mediatek_filogic_DEVICE_cudy_tr3000-256mb-v1=y -e CONFIG_TARGET_mediatek_filogic_DEVICE_cudy_tr3000-256mb-v1=y .config
grep -Fx CONFIG_PACKAGE_kmod-mt_wifi=y .config
make -j"$(nproc)"
PROFILE="$FIRMWARE_PROFILE" python3 "$project/scripts/package-firmware.py" "$VARIANT"
