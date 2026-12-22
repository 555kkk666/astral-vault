# Aero VPN — 鸿蒙界面演示

使用 ArkTS / ArkUI 实现，参考给定 APK 中可识别的连接、服务器列表与设置功能，采用独立名称和深蓝色界面。没有复制其品牌图片或原生协议库。

## 打开与运行
1. 在 DevEco Studio 26 中选择 Open，打开本 README 所在的 AeroVPN 文件夹。
2. 等待工程同步，打开 entry/src/main/ets/pages/Index.ets，使用 Previewer 预览。
3. 如需安装到设备，在 File > Project Structure > Signing Configs 配置自己的签名，选择设备后 Run。

## 演示功能
- 连接首页：模拟连接、取消、断开和时长计数。
- 服务器：中英文搜索、空结果提示、节点选择；切换节点会结束当前演示连接。
- 设置：连接说明、隐私说明和重置。
- 全程显示演示标记，不报告虚假的网速或真实安全状态。

## 验证范围
已使用本机 DevEco Studio 自带 Hvigor 完成 assembleHap 编译。产物为未签名 HAP；未完成真机或模拟器上的交互验证。

## 范围限制
本版本没有真实 VPN 隧道，不改变 IP，不加密或转发设备流量。真实版本需要服务器、凭据、协议适配和 HarmonyOS VPN 扩展。示例节点不是实际可用服务器。
