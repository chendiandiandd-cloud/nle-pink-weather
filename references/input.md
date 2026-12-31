# 粉色天气双拼的素材与参数

选主体在中部偏下的单张照片，让上方云朵取到易识别的局部。

## 如何填写

- inputs 按槽位顺序列出工作区内的真实文件路径，支持 JPEG、PNG、WebP 和 TIFF。脚本先校正 EXIF 方向，再裁切画面。
- cycle 默认关闭。只有用户接受重复素材时才可开启，按输入顺序循环填满空位。
- audio 可选，使用用户有权使用的本地音轨或带音轨的 MP4。音轨从头开始，过长截断，过短补静音，未传时导出无声视频。
- 支持从第一项开始按顺序部分覆盖 words，省略的尾项沿用默认。换字前检查字库和长度，保留必要的换行。
- 依次为三条装饰词、天气标题、说明、提示和按钮文案，标题和按钮用短句。

以下 JSON 展示完整槽位顺序，文件名仅用于说明。执行时换成实际投放返回的相对路径。

```json
{
  "inputs": [
    "media/01.jpg"
  ],
  "words": [
    "gelato",
    "afternoon",
    "pink pink",
    "Weather Unavailable",
    "The Weather app isn’t connected to the internet to view weather.",
    "Check your connection, then try again.",
    "Go to Settings"
  ]
}
```

## 预览与发布前检查

天气窗口是画面设计元素，没有真实定位、天气查询或按钮行为。

输出画布为 720 × 960，共 90 帧，每秒 30 帧。质检图的六格从左到右、从上到下对应原时间轴第 2, 17, 30, 45, 63, 82 帧，首帧编号为 0。必要时再查看完整视频。
