# Cudy TR3000 256MB v1 固件构建

每月 1 日 UTC 02:17 检查 chasey-dev 的 `25.12`。按上游完整提交去重。没有新提交时不编译、不重复发布。也可在 Actions 手动触发首次构建。勾选 `mini_only` 可只试编 MINI，产物留在 Actions，不发布。

MINI 镜像检查通过后编译 NOPROXY、HONK、PW&猫咪、DAED。五版均通过检查后，工作流将 ZIP、清单校验值和内核版本发布到本仓库的 Releases。MINI 不内置按键控制，其余四版内置 v7，滑动开关默认关闭。

## 启用

1. 将本项目提交到用于发布固件的 GitHub 仓库默认分支。
2. 将本地 `tr3000-prebuilt.tar.gz` 放在有授权的 HTTPS 下载位置，将下载地址设为 Actions Secret `TR3000_PREBUILT_URL`。预编译包不提交进仓库。工作流先核对 SHA-256，再解包。
3. 在 Actions 手动运行一次 **TR3000 256MB v1 firmware**，首次成功后，以后的月度检查会跳过已经发布的源码提交。
4. 分享公开仓库的 `/releases/latest`。公开发布前核对驱动和预编译包的再分发许可。

当前配置以 `0d8b624d6d33f7ba371086734201870839bef5de` 为基线。上游变更若与本地补丁冲突，编译会停止，等补丁适配后重试。
