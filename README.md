# 虚拟创制社 · Virtual Creation Club

单页静态站点，无构建步骤、无外部依赖，双击 `index.html` 即可打开（`assets/` 必须与它同级）。

## 目录

```
index.html              站点本体（HTML + CSS + JS 全部内联）
assets/                 站点实际引用的 15 个资源，由 tools/build_assets.py 生成
  hero-bg.jpg             首屏整屏背景（Minecraft 官方主视觉，16:9）
  hero-build.jpg          首屏右侧图框（社团原创，建筑作品 1）
  about-session.jpg       关于我们配图（社团活动照片 2）
  card-animation.jpg      活动卡片 · 动画
  card-building.jpg       活动卡片 · 建筑
  card-vr.jpg             活动卡片 · VR
  card-laser.svg          活动卡片 · 激光雕刻（手写矢量图）
  vision-bg.jpg           未来愿景面板背景
  gallery-1..3.jpg        作品现场缩略图
  logo-light.png          徽标 · 深色墨线版（浅色主题用）
  logo-dark.png           徽标 · 白色墨线版（深色主题用）
  favicon.png             站点图标
  join-qq.png             QQ 群二维码（裁切 + 静区，可直接扫）
src/                    原始素材，未压缩
 社团活动照片.jpg / 社团活动照片2.jpg / 社团徽标.png
 建筑作品-1.png / 建筑作品-2.png / 建筑作品-3.png / 招新qq群.jpg
 官网画面.png             官网主视觉原图（首屏背景的来源，顶部标语会被脚本裁掉）
downloads/
  PCL2.exe                社团分发的 PCL2 启动器，站点「软件支持」里直接下载
tools/
  build_assets.py         从 src/ 重新生成 assets/（Pillow + numpy）
archive/
  index-original.html     改造前的旧版页面，留档
check/                    开发过程中的截图与窄屏测试页
```

## 重新生成图片

```
python tools/build_assets.py
```

会读 `src/`、覆盖写 `assets/`，约 1 MB。改了原图或裁切参数后跑一次即可。

## 页面结构

`#home` 首屏 → 滚动横幅 → `#about` → `#activities` → `#gallery` → `#vision` → `#team` → `#tools` → `#join` → 页脚

## 维护提示

- 中英文靠 `data-cn` / `data-en` 属性（HTML 内容另有 `data-cn-html` / `data-en-html`）。**新增文案必须成对写上这两个属性**，否则切换语言时会停留在默认那份。
- 主题靠 `html[data-theme="light|dark"]`，徽标用 `.logo-ink` / `.logo-chalk` 两张图自动切换。
- 语言与主题选择记在 localStorage，刷新后保留。
- 所有外链都是 `target="_blank" rel="noopener noreferrer"`；站内链接用锚点。
- 图片懒加载：`loading="lazy"`，但二维码那张必须保持立即加载。
- 滚动横幅 `.ticker` 由两段完全相同的 `.ticker-group` 构成，动画位移 `-50%`。改内容时**两段必须一模一样**，否则循环处会跳。
- 首屏背景是 `.hero-bg > img`，两张遮罩层（`::before` 横向、`::after` 纵向）保证文字可读，颜色由 `--hero-veil-*` 变量按主题给。图本身用 `@keyframes hero-drift` 做 64 秒的缓慢推近（Ken Burns），`prefers-reduced-motion` 下自动停住。
- 想要真正的动态背景（官网那种循环视频）：把 mp4/webm 放进 `assets/`，把 `.hero-bg` 里的 `<img>` 换成 `<video autoplay muted loop playsinline poster="assets/hero-bg.jpg">`，遮罩层和动画都不用动。

## 第三方

页面提到的 Minecraft、SteamVR、3D One、Vivecraft、PCL2 均为其各自所有者的产品。本站为学生社团主页，与 Mojang、Microsoft、Valve、中望龙腾均无隶属关系。首屏背景取自 Minecraft 官方网站，其余建筑与活动图片均为社团原创；除 `downloads/PCL2.exe`（社团自用分发）外，所有下载链接都指向官方来源。
